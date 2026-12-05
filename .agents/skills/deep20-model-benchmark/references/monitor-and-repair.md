# Monitoring, ranking and repair

## Progress checks

Verify the detached screen, benchmark process, and owned caffeinate processes by asserted process identity and run ID. Read the run state and event log through the typed artifact readers. A stopped process with no completion record calls for interruption diagnosis. A live run can report cost with a lag while calls are in flight.

For each requested periodic update, lead with the candidate's question score, provisional matched rank, and scored game count. Show a compact Markdown table with the matched leader, the published edition leader, the candidate, and the chosen baseline. Prefer the preceding same-tier model when the user has not specified a baseline. Include finished/scheduled games, wins, scored losses, infrastructure failures, format violations, current subject/trial/turn, game cost, separate startup-check cost, process status, and ETA in Europe/Zurich when defensible. Use the run's observed wall-clock pace and state the sample size. With no completed games, report that timing and rank are pending. With few games, identify the ETA as rough. Omit ETA after completion or interruption.

Save a dated private report with the full ordered ranking and per-game baseline comparison. Include subject means and the equally weighted mean of subject means. Use this read-only helper from the checkout root with the installed workspace environment. Redirect stdout to the private report and pass `--running` only after verifying live process identity. Supply active and repair logs separately for startup cost.

```bash
PYTHONPATH=source/publication/compiler/src .venv/bin/python \
  .agents/skills/deep20-model-benchmark/scripts/matched_progress.py \
  MODEL RUN --baseline BASELINE --log PRIVATE_RUN_LOG --running
```

The helper reads current split publication data and the candidate's signed local artifacts. It selects local peers that share the recorded contract. If a local peer uses another accepted release revision, validate its recorded contract with the publication compiler and account for the peer offline. For variants or missing publication data, report progress and compare only against explicitly verified compatible runs. Check the selected edition's schema before using a legacy progress script.

## Ranking contract

- Compare each peer on exactly the candidate's scoring-eligible subject/trial positions. A win scores its counted questions. A scored model loss receives the question cap plus the edition penalty offset. An infrastructure failure is unscored.
- Select one execution per peer. Prefer the selected edition's published execution. For models without one, choose the compatible local execution with greatest scored coverage, then completed status and recency. Show an unranked peer's matched count when it lacks any required position.
- Validate schedule, repetitions, seed, profile, question limit, and the release contract. Accepted older revisions can carry experimental filenames. Record selected execution IDs, accepted revisions, repair history, and inventory differences. A partial match is provisional.
- Average trial scores within each subject, then average across represented subjects. Sort exact scores before rounding and share ranks on true ties. Include rank, model, matched score and matched/required games. In the baseline table show subject/trial, each score, candidate-minus-baseline difference, and candidate outcome. Negative differences favor the candidate.

## Repair and finish

When the process stops, verify the launcher exit, final event, exhaustive typed result, terminal positions, leaf results, summaries, and process cleanup. A run can finish with infrastructure failures and return exit 1.

Diagnose infrastructure failures offline. A narrow fix must preserve the recorded model, prompts, adjudication, and edition. Run focused offline checks. If preserving those contracts requires a change in authorization, report the blocker.

Before the one authorized repair pass, preserve original reports, manifest, diagnostics, and hashes of all scored leaf results. Dry-run the repository repair command for the same execution ID and normal history settings. Cap starts at one more per failed trial using durable attempt counts. For original failures that have started once, use `--max-repair-attempts 2`. Keep earlier attempt costs and provenance. Launch the repair detached with separate logs, verify startup and the first repaired turn, and update the heartbeat's process identities. Leave all scoring-eligible runs out of repair, including model losses.

Validate the repaired result, all expected positions, costs, and the original scored leaf hashes. Save the final report with matched scores, baseline comparison and any remaining infrastructure failures. Mark the result incomplete if any scheduled game is unscored. Delete the exact owned heartbeat through `automation_update` after completion or a terminal blocker. If deletion is unavailable, pause it through the API and report the outcome.
