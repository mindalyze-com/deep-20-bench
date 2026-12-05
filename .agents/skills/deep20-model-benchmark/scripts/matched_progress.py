"""Render matched scores and progress for a released Deep20Bench execution."""

import argparse
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
import re
from statistics import mean
from zoneinfo import ZoneInfo

from deep20_benchmark.artifacts import ArtifactStore
from deep20_benchmark.models import (
    BenchmarkContractViolationEvent, BenchmarkManifest, BenchmarkProgressEvent,
    CompletedTrialResult, ExecutionStatus, TrialFinishedEvent, TrialStartedEvent,
)
from deep20_publication.models import (
    PublicationLeaderboardDocument, PublicationManifestDocument, PublicationSubjectDocument,
)

ZONE = ZoneInfo("Europe/Zurich")

type Position = tuple[str, int]


@dataclass(frozen=True)
class ScoredRun:
    model_id: str
    name: str
    execution: str
    positions: dict[Position, int]
    wins: frozenset[Position]


def finished_games(events: tuple[BenchmarkProgressEvent, ...]) -> dict[Position, TrialFinishedEvent]:
    return {
        (str(event.identity.target_id), event.identity.trial_number): event
        for event in events if isinstance(event, TrialFinishedEvent)
    }


def score_local(
    store: ArtifactStore, manifest: BenchmarkManifest,
    finished: dict[Position, TrialFinishedEvent], failure_penalty: int,
) -> ScoredRun:
    scores: dict[Position, int] = {}
    wins = set()
    for key, event in finished.items():
        trial = store.load_trial_result(event.identity)
        if trial is None:
            raise ValueError(f"Terminal game has no saved result: {key}")
        if isinstance(trial, CompletedTrialResult) and trial.result.outcome.scoring_eligible:
            if trial.result.outcome.success:
                wins.add(key)
                scores[key] = trial.result.summary.counted_questions
            else:
                scores[key] = failure_penalty
    return ScoredRun(str(manifest.model.model_id), manifest.model.display_name,
                     str(manifest.request.execution_id), scores, frozenset(wins))


def score_published(
    leaderboard: PublicationLeaderboardDocument, publication: PublicationManifestDocument,
    positions: set[Position], data: Path,
) -> tuple[ScoredRun, ...]:
    references = {(run.model_id, run.execution_id) for run in publication.official_runs}
    subjects = {target for target, _ in positions}
    results = []
    for row in leaderboard.leaderboard:
        if row.execution_id is None:
            continue
        if (row.model.model_id, row.execution_id) not in references:
            raise ValueError(f"Leaderboard execution lacks an official reference: {row.execution_id}")
        scores = {}
        wins = set()
        for target in subjects:
            path = data / "runs" / row.execution_id / "subjects" / f"{target}.json"
            subject = PublicationSubjectDocument.model_validate_json(path.read_bytes())
            if (subject.edition_id, subject.execution_id, subject.target_id) != (publication.edition_id, row.execution_id, target):
                raise ValueError(f"Subject document identity differs: {path}")
            for trial in subject.trials:
                key = (target, trial.trial_number)
                if key in positions and trial.penalized_questions is not None:
                    if trial.penalized_questions % 1:
                        raise ValueError(f'Trial score is not a whole question count: {path}')
                    scores[key] = int(trial.penalized_questions)
                    if trial.status == "success":
                        wins.add(key)
        results.append(ScoredRun(row.model.model_id, row.model.display_name, row.execution_id,
                                 scores, frozenset(wins)))
    return tuple(results)


def score_local_peers(
    store: ArtifactStore, candidate: BenchmarkManifest, published_ids: set[str],
    failure_penalty: int,
) -> tuple[ScoredRun, ...]:
    results = []
    for model_dir in sorted(store.runs_root.glob("M-*")):
        if model_dir.name in published_ids or model_dir.name == str(candidate.model.model_id):
            continue
        compatible: list[tuple[int, bool, str, ScoredRun]] = []
        for run_dir in sorted(model_dir.iterdir()):
            try:
                manifest = store.load_manifest(model_dir.name, run_dir.name)
            except ValueError:
                continue
            if manifest is None or (
                manifest.definition != candidate.definition
                or manifest.subject_catalog_hash != candidate.subject_catalog_hash
                or manifest.oracle_contract_hash != candidate.oracle_contract_hash
                or manifest.request.base_seed != candidate.request.base_seed
                or manifest.request.edition != candidate.request.edition
            ):
                continue
            state = store.load_state(model_dir.name, run_dir.name)
            finished = finished_games(store.load_events(model_dir.name, run_dir.name))
            result = score_local(store, manifest, finished, failure_penalty)
            completed = state is not None and state.status is ExecutionStatus.COMPLETED
            compatible.append((len(result.positions), completed, manifest.created_at, result))
        if compatible:
            results.append(max(compatible, key=lambda option: option[:3])[3])
    return tuple(results)


def question_score(run: ScoredRun, positions: set[Position]) -> Fraction:
    targets = {target for target, _ in positions}
    return mean(
        mean(Fraction(run.positions[key]) for key in positions if key[0] == target)
        for target in targets
    )


def display_score(value: Fraction) -> str:
    return f"{Decimal(value.numerator) / Decimal(value.denominator):.2f}"


def render_ranking(runs: tuple[ScoredRun, ...], positions: set[Position]) -> list[str]:
    ranked = sorted(
        (question_score(run, positions), run.model_id)
        for run in runs if positions.issubset(run.positions)
    )
    by_model = {run.model_id: run for run in runs}
    header = "| Rank | Model | Score | Matched games | Execution |"
    lines = ["## Matched ranking", "", header, "| ---: | --- | ---: | ---: | --- |"]
    last_score = None
    rank = 0
    for index, (score, model_id) in enumerate(ranked, 1):
        if score != last_score:
            rank = index
            last_score = score
        run = by_model[model_id]
        lines.append(f"| {rank} | {run.name} | {display_score(score)} | "
                     f"{len(positions)}/{len(positions)} | {run.execution} |")
    for run in runs:
        if not positions.issubset(run.positions):
            lines.append(f"| Unranked | {run.name} | | {len(positions.intersection(run.positions))}/"
                         f"{len(positions)} | {run.execution} |")
    return lines


def render_baseline(candidate: ScoredRun, baseline: ScoredRun) -> list[str]:
    lines = [
        f"## Comparison with {baseline.name}", "",
        "| Subject/trial | Candidate | Baseline | Difference | Candidate outcome |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    positions = set(candidate.positions)
    for target, number in sorted(positions):
        key = (target, number)
        score = candidate.positions[key]
        comparison = baseline.positions.get(key)
        shown = comparison if comparison is not None else ""
        difference = f"{score - comparison:+d}" if comparison is not None else ""
        outcome = "Win" if key in candidate.wins else "Loss"
        lines.append(f"| {target} / {number} | {score} | {shown} | {difference} | {outcome} |")
    groups = [(f"{target} mean", {key for key in positions if key[0] == target})
              for target in sorted({target for target, _ in positions})]
    for label, keys in (*groups, ("Overall", positions)):
        score = display_score(question_score(candidate, keys))
        if keys.issubset(baseline.positions):
            comparison = display_score(question_score(baseline, keys))
            difference = display_score(question_score(candidate, keys) - question_score(baseline, keys))
        else:
            comparison = difference = ""
        lines.append(f"| {label} | {score} | {comparison} | {difference} | |")
    return lines


def args_from_cli() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", help="Registered model ID")
    parser.add_argument("execution", help="Benchmark execution ID")
    parser.add_argument("--baseline", help="Baseline model ID. Defaults to the published leader.")
    parser.add_argument("--log", type=Path, action="append", default=[], help="Private startup or repair log")
    parser.add_argument("--running", action="store_true", help="Show ETA after verifying the benchmark process")
    parser.add_argument("--project-root", type=Path, default=Path.cwd(), help="Deep20Bench checkout")
    return parser.parse_args()


def main() -> None:
    args = args_from_cli()
    now = datetime.now(ZONE)
    root = args.project_root.resolve()
    data = root / "docs/data"
    store = ArtifactStore(root)
    manifest = store.load_manifest(args.model, args.execution)
    state = store.load_state(args.model, args.execution)
    if manifest is None or state is None:
        raise SystemExit("Benchmark manifest or state is missing.")
    edition = manifest.request.edition
    if edition is None or edition.classification != "standard":
        raise SystemExit("Matched publication reports require a standard released edition.")
    edition_data = data / "editions" / edition.edition_id
    leaderboard = PublicationLeaderboardDocument.model_validate_json((edition_data / "leaderboard.json").read_bytes())
    publication = PublicationManifestDocument.model_validate_json((edition_data / "manifest.json").read_bytes())
    cohort = publication.active_cohort
    if (
        leaderboard.edition_id != edition.edition_id
        or publication.edition_id != edition.edition_id
        or str(manifest.definition.benchmark_id) != cohort.benchmark_id
        or tuple(map(str, manifest.definition.subject_ids)) != cohort.target_ids
        or manifest.definition.iterations != cohort.iterations
        or manifest.request.base_seed != cohort.base_seed
        or manifest.definition.game_policy.max_questions != cohort.max_questions
        or edition.score.failure_penalty_offset != publication.score_policy.failure_penalty_offset
    ):
        raise SystemExit("Recorded benchmark and published edition contracts differ.")

    events = store.load_events(args.model, args.execution)
    finished = finished_games(events)
    penalty = cohort.max_questions + publication.score_policy.failure_penalty_offset
    candidate = score_local(store, manifest, finished, penalty)
    positions = set(candidate.positions)
    failures = len(finished) - len(positions)
    losses = len(positions) - len(candidate.wins)
    violations = sum(isinstance(event, BenchmarkContractViolationEvent) for event in events)
    log_costs = [
        Decimal(value)
        for log in args.log
        for value in re.findall(r"benchmark\.canary .* cost_usd=(\d+\.\d+)", log.read_text())
    ]
    recorded_startup = f"about ${sum(log_costs):.5f}" if log_costs else "unavailable"
    launch = args.running and state.status is ExecutionStatus.RUNNING

    lines = [f"# {candidate.name} benchmark progress", "", f"Date: {now.isoformat(timespec='seconds')}", ""]
    if positions:
        published = tuple(run for run in score_published(leaderboard, publication, positions, data)
                          if run.model_id != candidate.model_id)
        local = score_local_peers(store, manifest, {run.model_id for run in published}, penalty)
        runs = (candidate, *published, *local)
        comparable = [question_score(run, positions) for run in runs if positions.issubset(run.positions)]
        score = question_score(candidate, positions)
        rank = 1 + sum(other < score for other in comparable)
        rank_type = "matched rank" if len(positions) == state.scheduled_trials else "provisional rank"
        placement = f"tied at {rank_type}" if comparable.count(score) > 1 else f"at {rank_type}"
        lines.append(f"{candidate.name} averages {display_score(score)} questions and is {placement} "
                     f"{rank} of {len(comparable)} on {len(positions)} matched games.")
    else:
        lines.append("Matched scores are pending the first scoring-eligible game.")

    lines.extend([
        f"Finished {len(finished)}/{state.scheduled_trials} games with {len(candidate.wins)} wins, "
        f"{losses} scored losses, {failures} infrastructure failures and {violations} format violations.",
        f"Recorded state is {state.status.value}." + (" The benchmark process is live." if launch else ""),
        f"Recorded game cost is ${state.accumulated_cost_usd:.4f}. Startup cost is {recorded_startup}.",
    ])
    if state.current_trial_id is not None:
        turn = (f"turn {state.current_turn}" if state.current_turn is not None else "awaiting the first resolved turn")
        lines.append(f"Current position is {state.current_target_id}, {state.current_trial_id}, {turn}.")
    if launch and len(finished) < state.scheduled_trials:
        if finished:
            start = min(datetime.fromisoformat(event.recorded_at)
                        for event in events if isinstance(event, TrialStartedEvent))
            last = max(datetime.fromisoformat(event.recorded_at) for event in finished.values())
            seconds = (last - start).total_seconds() / len(finished)
            elapsed = (now - last).total_seconds()
            remaining = max(seconds, seconds * (state.scheduled_trials - len(finished)) - elapsed)
            eta = now + timedelta(seconds=remaining)
            lines.append(f"Estimated finish is {eta:%H:%M} Zurich time, based on the "
                         f"{seconds / 60:.1f}-minute pace across {len(finished)} completed games.")
        else:
            lines.append("ETA is pending the first completed game.")

    if positions:
        lines.extend(["", *render_ranking(runs, positions), ""])
        lines.append(f"Published peers use the edition {edition.edition_id} leaderboard selections. "
                     "Selected runs may use accepted Oracle revisions and different historical cache inventories. "
                     "Local peers share the recorded contract and are selected by scored coverage, completion, and recency.")
        leader = next((row for row in leaderboard.leaderboard if row.rank == 1), None)
        baseline_id = args.baseline or (leader.model.model_id if leader is not None else None)
        baseline = next((run for run in runs if run.model_id == baseline_id), None)
        if baseline is not None:
            lines.extend(["", *render_baseline(candidate, baseline)])
        elif baseline_id is not None:
            lines.extend(["", f"No verified matched baseline is available for {baseline_id}."])
    print("\n".join(lines))


if __name__ == "__main__":
    main()
