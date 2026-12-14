<script setup lang="ts">
import { computed, watch } from "vue";
import { useRoute } from "vue-router";

import ErrorState from "@/components/ErrorState.vue";
import LoadingState from "@/components/LoadingState.vue";
import ModelName from "@/components/ModelName.vue";
import PublicationTime from "@/components/PublicationTime.vue";
import RankBadge from "@/components/RankBadge.vue";
import { getModel, peekModel } from "@/lib/api";
import {
  date,
  duration,
  formatCount,
  moneyEpisode,
  number,
  outcomeLabel,
  plural,
  reasoningEffortLabel,
} from "@/lib/format";
import {
  editionRoute,
  comparisonRoute,
  episodeRoute,
  modelRoute,
  runRoute,
  subjectRoute,
} from "@/lib/route-location";
import { setRouteContext, useActiveRouteContext } from "@/lib/route-context";
import type {
  PublicModelObservation,
  PublicModelRound,
  PublicModelSubjectResult,
} from "@/lib/types";
import { useEditionContext } from "@/lib/use-edition-context";
import { useKeyedPublicationLoad } from "@/lib/use-keyed-publication-load";

const route = useRoute();
const { editionId, selectedEdition } = useEditionContext();
const slug = computed(() => String(route.params.slug ?? ""));
const { document, loading, error, reload } = useKeyedPublicationLoad({
  parameters: (): [string, string] => [editionId.value, slug.value],
  clearBeforeLoad: true,
  load: getModel,
  initial: () => peekModel(editionId.value, slug.value),
  fallbackError: "The model summary could not be loaded.",
});

const model = computed(() => document.value);
const result = computed(() => model.value?.result ?? null);
const name = computed(() => result.value?.model.display_name ?? "");
const executionId = computed(() => result.value?.execution_id ?? "");
const editionLabel = computed(() => selectedEdition.value?.label ?? editionId.value);
const subjectsById = computed(() => new Map(
  (model.value?.subjects ?? []).map((subject) => [subject.target_id, subject]),
));
const roundsById = computed(() => new Map(
  (model.value?.subjects ?? []).flatMap((subject) =>
    subject.rounds.map((item) => [`${item.target_id}/${item.trial_id}`, item] as const)),
));
const history = computed(() => model.value?.runs?.length ? model.value.runs : result.value ? [result.value] : []);
const example = computed(() => {
  const reference = model.value?.observations.find(item => item.kind === "fewest_questions")?.rounds[0];
  return reference ? roundFor(reference) : undefined;
});
const formatErrors = computed(() => result.value?.contract?.violations ?? 0);

const ordinal = (value: number): string => {
  const tens = value % 100;
  const suffix = tens >= 11 && tens <= 13 ? "th"
    : ({ 1: "st", 2: "nd", 3: "rd" } as Record<number, string>)[value % 10] ?? "th";
  return `${value}${suffix}`;
};
const subjectStanding = (subject: PublicModelSubjectResult): string =>
  subject.rank === null
    ? "no ranked result"
    : subject.rank === 1
      ? `best of ${subject.ranked_models} models`
      : `${ordinal(subject.rank)} of ${subject.ranked_models} models`;
const subjectName = (targetId: string | null): string =>
  targetId === null ? "" : subjectsById.value.get(targetId)?.display_name ?? targetId;
const roundLabel = (trialNumber: number): string => `round ${trialNumber}`;
const roundFor = (reference: { target_id: string; trial_id: string }): PublicModelRound | undefined =>
  roundsById.value.get(`${reference.target_id}/${reference.trial_id}`);
const roundLink = (item: { target_id: string; trial_id: string }) =>
  episodeRoute(executionId.value, item.target_id, item.trial_id);

interface ObservationGroup {
  title: string;
  kinds: readonly PublicModelObservation["kind"][];
  empty?: string;
}
const groups: readonly ObservationGroup[] = [
  { title: "Best ranks vs other models", kinds: ["strongest_subject"] },
  { title: "Lowest ranks vs other models", kinds: ["hardest_subject"] },
  {
    title: "Single rounds",
    kinds: ["fewest_questions", "most_questions", "uneven_subject", "wrong_guesses"],
  },
  {
    title: "Failed rounds and format errors",
    kinds: ["model_failure", "format_errors"],
    empty: "Every round was solved, and every reply used the required format.",
  },
];
const groupObservations = (group: ObservationGroup): PublicModelObservation[] =>
  (model.value?.observations ?? []).filter((item) => group.kinds.includes(item.kind));

const observationText = (observation: PublicModelObservation): string => {
  const subject = observation.target_id === null
    ? undefined
    : subjectsById.value.get(observation.target_id);
  const first = observation.rounds[0] === undefined ? undefined : roundFor(observation.rounds[0]);
  switch (observation.kind) {
    case "strongest_subject":
    case "hardest_subject":
      return subject === undefined
        ? ""
        : `${subject.display_name}: ${subjectStanding(subject)}, average ` +
          `${number(observation.value)} questions.`;
    case "fewest_questions":
      return `Fewest questions in a solved round: ${observation.count ?? "-"}, on ` +
        `${subjectName(observation.target_id)}.`;
    case "most_questions":
      return `Most questions in a solved round: ${observation.count ?? "-"}, on ` +
        `${subjectName(observation.target_id)}.`;
    case "uneven_subject": {
      const values = observation.rounds
        .map((reference) => roundFor(reference)?.penalized_questions)
        .filter((value): value is string => value !== null && value !== undefined)
        .map(Number);
      return `Largest spread between rounds: ${subjectName(observation.target_id)}, from ` +
        `${number(Math.min(...values), 0)} to ${number(Math.max(...values), 0)} questions.`;
    }
    case "wrong_guesses": {
      const total = observation.count ?? 0;
      const most = Number(observation.value ?? 0);
      const rounds = model.value?.result.terminal_trials ?? "-";
      if (total === 1) {
        return `1 wrong guess in ${rounds} rounds, on ${subjectName(observation.target_id)}.`;
      }
      return most <= 1
        ? `${formatCount(total, "wrong guess", "wrong guesses")} in ${rounds} rounds, ` +
          "never more than one per round."
        : `${formatCount(total, "wrong guess", "wrong guesses")} in ${rounds} rounds, ` +
          `up to ${most} in one round on ${subjectName(observation.target_id)}.`;
    }
    case "model_failure":
      return `Not solved: ${subjectName(observation.target_id)}. ` +
        `${outcomeLabel(first?.terminal_reason ?? "model_failure")} after ` +
        `${observation.count ?? "-"} questions; scored as ${number(observation.value, 0)}.`;
    case "format_errors":
      return `${formatCount(observation.count ?? 0, "format error")} in ` +
        `${formatCount(observation.rounds.length, "round")}. Each one before the question limit ` +
        "used a counted turn.";
  }
  return "";
};

const scopeText = computed(() => {
  const current = model.value;
  if (current === null) return "";
  const subjects = current.subjects.length;
  return `This run used ${subjects} fixed ${plural(subjects, "subject")}, ` +
    `${current.iterations} ${plural(current.iterations, "round")} each, a ` +
    `${current.max_questions}-question limit, and reasoning setting ` +
    `${reasoningEffortLabel(current.result.model.reasoning_effort).toLowerCase()}. ` +
    "They do not predict results on other subjects or settings.";
});

const applyContext = useActiveRouteContext(() => {
  if (result.value === null) return;
  setRouteContext({
    title: name.value,
    description: `Deep20Bench results for ${name.value} in edition ${editionLabel.value}.`,
    level: "Model summary",
    position: null,
    crumbs: [
      { label: "Results", to: editionRoute("results") },
      { label: "Models", to: editionRoute("models") },
      { label: name.value },
    ],
    previous: null,
    next: null,
  });
});
watch(result, applyContext);
</script>

<template>
  <div id="route-content" class="page model-page" tabindex="-1">
    <LoadingState v-if="loading && model === null" label="Loading model summary" />
    <ErrorState v-else-if="error && model === null" :message="error" @retry="reload" />

    <template v-else-if="model !== null && result !== null">
      <section class="page-hero site-boundary-shell">
        <div class="page-hero-inner site-boundary">
          <div>
            <p class="eyebrow">Model summary · Edition {{ editionLabel }}</p>
            <h1><ModelName :name="name" dark /></h1>
            <div class="button-row">
              <RouterLink class="button button-primary run-callout" :to="runRoute(executionId)">
                Open full run →
              </RouterLink>
              <RouterLink class="button button-secondary" :to="comparisonRoute([executionId], editionId)">
                Compare this run
              </RouterLink>
            </div>
            <p class="run-cta-hint">All {{ result.terminal_trials }} rounds with questions, answers, guesses and sources.</p>
          </div>
          <div class="recent-runs">
            <p class="eyebrow">Question score · Lower is better</p>
            <RouterLink
              v-for="run in history.slice(0, 2)"
              :key="run.execution_id!"
              :to="runRoute(run.execution_id!)"
            >
              <span>{{ run.execution_id === executionId ? 'Latest' : 'Previous' }}</span>
              <PublicationTime v-if="run.completed_at" :value="run.completed_at"
                :date-only="history.every(item => item === run || !item.completed_at || date(item.completed_at) !== date(run.completed_at!))" />
              <strong>{{ number(run.question_score) }}</strong>
              <span aria-hidden="true">→</span>
            </RouterLink>
            <RouterLink v-if="history[1]?.execution_id" class="compare-dates"
              :to="comparisonRoute([history[1].execution_id, executionId], editionId, history[1].execution_id)">
              Compare these dates →
            </RouterLink>
          </div>
        </div>
      </section>

      <nav class="model-sections site-boundary-shell" aria-label="Model results">
        <div class="site-boundary">
          <a href="#observations">Highlights</a>
          <a href="#subjects">Subjects</a>
          <a href="#history">Runs ({{ history.length }})</a>
          <RouterLink :to="editionRoute('models')">All models →</RouterLink>
        </div>
      </nav>

      <section class="content-section" aria-labelledby="model-result-title">
        <div class="content-inner">
          <h2 id="model-result-title" class="visually-hidden">Result</h2>
          <dl class="stats-grid model-facts">
            <div>
              <dt>Rank</dt>
              <dd class="model-rank">
                <RankBadge :rank="result.rank" />
                <span>of {{ model.ranked_models }} models</span>
              </dd>
            </div>
            <div>
              <dt>Question score</dt>
              <dd>
                {{ number(result.question_score) }}
                <small>
                  Lower is better.
                  <template v-if="result.question_score_confidence_interval !== null">
                    95% confidence interval
                    {{ number(result.question_score_confidence_interval.lower) }} to
                    {{ number(result.question_score_confidence_interval.upper) }}.
                  </template>
                </small>
              </dd>
            </div>
            <div>
              <dt>Rounds solved</dt>
              <dd>
                {{ result.successful }} of {{ result.terminal_trials }}
                <small>{{ formatCount(formatErrors, "format error") }}</small>
              </dd>
            </div>
            <div>
              <dt>Guesser cost per round</dt>
              <dd>
                {{ moneyEpisode(result.guesser_cost_per_episode_usd) }}
                <small>
                  <template v-if="result.guesser_think_time_per_episode_ms !== null">
                    Model time {{ duration(Number(result.guesser_think_time_per_episode_ms)) }}.
                  </template>
                </small>
              </dd>
            </div>
          </dl>
          <RouterLink v-if="example" class="example-round" :to="roundLink(example)">
            <span>
              <strong>Fewest questions in a solved round</strong>
              {{ subjectName(example.target_id) }} · Round {{ example.trial_number }} ·
              {{ formatCount(example.counted_questions, "question") }}
            </span>
            <span>Read the transcript →</span>
          </RouterLink>
        </div>
      </section>

      <section id="observations" class="content-section" aria-labelledby="model-observations-title">
        <div class="content-inner">
          <header class="section-heading">
            <div>
              <p class="eyebrow">Observations</p>
              <h2 id="model-observations-title">Latest run highlights.</h2>
            </div>
            <p>
              {{ scopeText }}
            </p>
          </header>
          <div class="observation-groups">
            <section
              v-for="group in groups"
              :key="group.title"
              class="observation-group"
              :aria-label="group.title"
            >
              <h3>{{ group.title }}</h3>
              <ul v-if="groupObservations(group).length > 0">
                <li
                  v-for="(observation, index) in groupObservations(group)"
                  :key="`${observation.kind}-${index}`"
                >
                  {{ observationText(observation) }}
                  <span class="observation-rounds">
                    <template v-for="(reference, position) in observation.rounds" :key="reference.trial_id + reference.target_id">
                      <template v-if="position > 0">, </template>
                      <RouterLink :to="roundLink(reference)">
                        <template v-if="observation.kind === 'format_errors'">
                          {{ subjectName(reference.target_id) }}
                        </template>
                        {{ roundLabel(roundFor(reference)?.trial_number ?? 0) }}
                      </RouterLink>
                    </template>
                  </span>
                </li>
              </ul>
              <p v-else-if="group.empty">{{ group.empty }}</p>
            </section>
          </div>
        </div>
      </section>

      <section id="subjects" class="content-section" aria-labelledby="model-subjects-title">
        <div class="content-inner">
          <header class="section-heading">
            <div>
              <p class="eyebrow">Subjects</p>
              <h2 id="model-subjects-title">Results by subject.</h2>
            </div>
            <p>
              Failed rounds count as {{ model.max_questions + 1 }} questions. Rank compares
              this subject's average with the other models in edition {{ editionLabel }}.
              Round links show the question count. Select one to read its transcript.
            </p>
          </header>
          <div class="table-wrap">
            <table class="data-table model-subject-table stacked-table">
              <thead>
                <tr>
                  <th scope="col">Subject</th>
                  <th scope="col" data-numeric>Average questions</th>
                  <th scope="col" data-numeric>Subject rank</th>
                  <th scope="col" data-numeric>Solved</th>
                  <th scope="col">Rounds</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="subject in model.subjects" :key="subject.target_id">
                  <th scope="row">
                    <RouterLink :to="subjectRoute(executionId, subject.target_id)">
                      {{ subject.display_name }}
                    </RouterLink>
                  </th>
                  <td data-numeric><span class="cell-label">Avg. questions</span>{{ number(subject.average_questions) }}</td>
                  <td data-numeric>
                    <span class="cell-label">Rank</span>
                    {{ subject.rank === null ? "-" : `${subject.rank} of ${subject.ranked_models}` }}
                  </td>
                  <td data-numeric><span class="cell-label">Solved</span>{{ subject.successful }} of {{ subject.rounds.length }}</td>
                  <td class="round-links">
                    <template v-for="item in subject.rounds" :key="item.trial_id">
                      <RouterLink
                        v-if="item.status !== 'infrastructure_failure'"
                        :to="roundLink(item)"
                        :aria-label="`Round ${item.trial_number}: ${item.status === 'success' ? `solved in ${item.counted_questions} questions` : outcomeLabel(item.terminal_reason ?? item.status)}`"
                      >
                        <span>R{{ item.trial_number }}</span>
                        {{ item.status === "success" ? item.counted_questions : "Failed" }}
                      </RouterLink>
                      <span v-else>{{ outcomeLabel(item.status) }}</span>
                    </template>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </section>

      <section id="history" class="content-section" aria-labelledby="model-history-title">
        <div class="content-inner">
          <header class="section-heading">
            <div>
              <p class="eyebrow">Runs</p>
              <h2 id="model-history-title">Runs of this model.</h2>
            </div>
            <p>
              Each test date keeps its own score and complete report. The latest qualifying run represents this model in the leaderboard. Scores are never averaged across dates.
            </p>
          </header>
          <div class="run-history-table">
            <table class="stacked-table">
              <caption class="visually-hidden">Dated runs of {{ name }} in edition {{ editionLabel }}</caption>
              <thead><tr><th>Completed</th><th>Question score</th><th>Solved</th><th>Format errors</th><th>Explore</th></tr></thead>
              <tbody><tr v-for="run in history" :key="run.execution_id!" :class="{ 'latest-run': run.is_latest !== false }">
                <th scope="row"><PublicationTime v-if="run.completed_at" :value="run.completed_at" /><small>{{ run.is_latest !== false ? 'Latest' : 'Earlier run' }}</small></th>
                <td><span class="cell-label">Score</span>{{ number(run.question_score) }}</td>
                <td><span class="cell-label">Solved</span>{{ run.successful }}/{{ run.terminal_trials }}</td>
                <td><span class="cell-label">Format errors</span>{{ run.contract?.violations ?? 0 }}</td>
                <td><RouterLink :to="runRoute(run.execution_id!)">Open run →</RouterLink>
                  <RouterLink v-if="run.execution_id !== executionId" :to="comparisonRoute([run.execution_id!, executionId], editionId, run.execution_id!)">Compare with latest →</RouterLink>
                </td>
              </tr></tbody>
            </table>
          </div>
          <ul v-if="model.other_editions.length" class="run-history">
            <li v-for="other in model.other_editions" :key="other.edition_id">Edition {{ other.edition_label }}:
              <RouterLink :to="modelRoute(other.slug, other.edition_id)">question score {{ number(other.question_score) }}</RouterLink>.
              Each edition uses different subjects and rules. Compare scores within one edition.
            </li>
          </ul>
          <p class="model-related">
            See also the <RouterLink :to="editionRoute('results')">results overview</RouterLink>,
            <RouterLink :to="editionRoute('methodology')">how scoring works</RouterLink>, and the
            <RouterLink :to="editionRoute('data')">data downloads</RouterLink>.
          </p>
        </div>
      </section>
    </template>
  </div>
</template>

<style scoped>
.page-hero { padding-block: clamp(1.75rem, 4vw, 3.5rem); }
.page-hero-inner { align-items: center; }
.page-hero h1 { max-width: none; font-size: clamp(2.35rem, 5vw, 4.5rem); }
.button-row { margin-top: 1.25rem; }
.run-cta-hint {
  margin: 0.8rem 0 0;
  color: var(--text-inverse-muted);
  font-size: var(--text-small);
}

.recent-runs { min-width: 0; }
.recent-runs .eyebrow { color: var(--text-inverse-muted); }
.recent-runs a {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  min-height: 52px;
  border-top: var(--rule-inverse);
  font-size: var(--text-small);
  text-decoration: none;
}

.recent-runs a:hover { text-decoration: underline; }
.recent-runs a > span:first-child { width: 4rem; color: var(--text-inverse-muted); }
.recent-runs strong { margin-left: auto; font-size: 1.25rem; font-variant-numeric: tabular-nums; }
.recent-runs a:first-of-type strong,
.recent-runs .compare-dates { color: var(--acid); }
.recent-runs .compare-dates { min-height: 44px; font-weight: var(--font-weight-semibold); }
.model-sections { background: var(--surface-raised); border-bottom: var(--rule-default); }
.model-sections > div { display: flex; gap: clamp(0.65rem, 4vw, 2rem); }
.model-sections a {
  display: flex;
  align-items: center;
  min-height: 48px;
  color: var(--blue-ink);
  font-size: var(--text-small);
  font-weight: var(--font-weight-semibold);
  text-underline-offset: 0.2em;
}

.model-sections a:last-child { margin-left: auto; }
.content-section { padding-block: clamp(1.5rem, 3vw, 3rem); }
.section-heading { margin-bottom: 1.4rem; gap: 1rem; }
.section-heading h2 { max-width: none; font-size: clamp(2rem, 3vw, 3rem); }
.model-facts { margin: 0; }
.example-round {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  padding: 1rem 1.25rem;
  border: var(--rule-default);
  border-left: 3px solid var(--blue);
  border-top: 0;
  background: var(--surface-raised);
  font-size: var(--text-small);
  text-decoration: none;
}

.example-round strong { display: block; margin-bottom: 0.2rem; }
.example-round span:last-child { color: var(--blue-ink); font-weight: var(--font-weight-bold); }
.example-round:hover span:last-child { text-decoration: underline; }

.model-facts dd small {
  display: block;
  margin-top: 0.35rem;
  color: var(--text-secondary);
  font-size: var(--text-small);
  font-weight: var(--font-weight-medium);
  line-height: 1.4;
}

.model-rank {
  display: flex;
  gap: 0.5rem;
  align-items: center;
}

.model-rank span {
  font-size: var(--text-small);
}

.observation-groups {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 1.5rem 2.5rem;
}

.observation-group h3 {
  margin: 0 0 0.5rem;
  font-size: var(--text-body);
}

.observation-group ul {
  margin: 0;
  padding-left: 1.1rem;
}

.observation-group li + li {
  margin-top: 0.4rem;
}

.observation-rounds {
  color: var(--text-secondary);
}

.observation-rounds a { white-space: nowrap; color: var(--blue-ink); }
.model-subject-table tbody :is(td, th) { vertical-align: middle; padding-block: 0.4rem; }
.model-subject-table tbody a {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  color: var(--blue-ink);
  text-underline-offset: 0.18em;
}

.round-links a {
  gap: 0.35rem;
  margin-right: 0.3rem;
  padding-inline: 0.55rem;
  background: var(--surface-accent-soft);
  font-weight: var(--font-weight-bold);
  text-decoration: none;
}

.round-links a:hover { text-decoration: underline; }
.round-links span { color: var(--text-secondary); font-size: var(--text-caption); }


.run-history {
  margin: 0 0 1.25rem;
  padding-left: 1.1rem;
}

.run-history li + li {
  margin-top: 0.4rem;
}

@media (max-width: 760px) {
  .observation-groups {
    grid-template-columns: minmax(0, 1fr);
  }

  .model-facts {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .button-row { gap: 0.5rem; }
  .button-row a { flex: 1 0 auto; padding-inline: 0.45rem; }
  .model-sections > div { gap: 0; justify-content: space-between; }
  .model-sections a { font-size: 0.78rem; }
  .model-sections a:last-child { margin: 0; }
  .recent-runs time { min-width: 0; }
  .model-facts > div { padding: 0.85rem; }
  .model-facts dd small { font-size: 0.8rem; }
  .model-rank { flex-wrap: wrap; }
}
.run-history-table { overflow-x: auto; margin: 1rem 0; border: var(--rule-default); border-radius: 6px; }
.run-history-table table { width: 100%; border-collapse: collapse; text-align: left; font-size: 0.875rem; }
.run-history-table th, .run-history-table td { padding: 0.85rem 1rem; border-bottom: var(--rule-default); white-space: nowrap; }
.run-history-table thead { background: var(--surface-raised); }
.run-history-table small { display: block; color: var(--text-secondary); font-size: 0.75rem; font-weight: 400; margin-top: 0.2rem; }
.run-history-table td:last-child a { display: block; padding-block: 0.4rem; min-height: 44px; }
.latest-run { background: var(--surface-accent-soft); }

@media (max-width: 900px) {
  .round-links a { margin: 0; flex: 1 0 auto; justify-content: center; }
  .run-history-table td:last-child a { display: inline-flex; align-items: center; padding-right: 0.6rem; color: var(--blue-ink); }

}
</style>
