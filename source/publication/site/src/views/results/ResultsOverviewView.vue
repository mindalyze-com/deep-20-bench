<script setup lang="ts">
import { runLabel, useRunSelection } from "@/lib/run-selection";
import { computed, ref } from "vue";
import { useRouter } from "vue-router";

import ComparisonRankingTable from "@/components/ComparisonRankingTable.vue";
import InfoPopover from "@/components/InfoPopover.vue";
import MetricGrid, { type MetricGridItem } from "@/components/MetricGrid.vue";
import MobileResultCard from "@/components/MobileResultCard.vue";
import ModelRunLink from "@/components/ModelRunLink.vue";
import QuestionScore from "@/components/QuestionScore.vue";
import RankBadge from "@/components/RankBadge.vue";
import ResultHelp from "@/components/ResultHelp.vue";
import ResultsContent from "@/components/ResultsContent.vue";
import ScoreDotPlot from "@/components/ScoreDotPlot.vue";
import RunHistoryChart from "@/components/RunHistoryChart.vue";
import SubjectScoreTable from "@/components/SubjectScoreTable.vue";
import { resultHistory } from "@/lib/run-history-chart";
import {
  getLeaderboard,
  getManifest,
  peekLeaderboard,
  peekManifest,
} from "@/lib/api";
import {
  confidenceIntervalLabel,
  contractPercent,
  formatCount,
  duration,
  money,
  moneyEpisode,
  number,
  percent,
} from "@/lib/format";
import { usePageRouteContext } from "@/lib/route-context";
import { hasScoreTies, leaderboardLead, rankPresentation } from "@/lib/rank-presentation";
import { editionRoute, modelSummaryRoute, runRoute } from "@/lib/route-location";
import {
  leaderboardScoreDot,
  questionScoreChartSummary,
  questionScoreRankingRule,
  type ScoreDot,
} from "@/lib/result-chart";
import type { LeaderboardRow, ManifestDocument } from "@/lib/types";
import { leaderboardSortAccessors, useTableSort } from "@/lib/use-table-sort";
import { usePublicationLoad } from "@/lib/use-publication-load";
import { useRepeatAverages } from "@/lib/use-repeat-averages";

const initialLeaderboard = peekLeaderboard();
const initialManifest = peekManifest();
const resultData = ref(initialLeaderboard);
const { allRuns } = useRunSelection();
const leaderboard = computed(() => (allRuns.value ? resultData.value?.runs ?? resultData.value?.leaderboard : resultData.value?.leaderboard) ?? []);
const manifest = ref<ManifestDocument | null>(initialManifest);
const lead = computed(() => leaderboardLead(resultData.value?.leaderboard ?? []));
const otherRuns = computed(() => {
  const current = new Set(resultData.value?.leaderboard.map(row => row.model.model_id));
  return (resultData.value?.runs ?? []).filter(row =>
    row.execution_id !== null && !current.has(row.model.model_id));
});
const router = useRouter();
const {
  averages: repeatAverages,
  loading: repeatAveragesLoading,
  error: repeatAveragesError,
  load: loadRepeatAverages,
} = useRepeatAverages();

usePageRouteContext({
  title: "Results",
  description: "Compare official Deep20Bench model scores, outcomes, costs, and time.",
});

const rows = computed(() =>
  leaderboard.value
    .filter((row) => row.status === "evaluated")
    .sort(
      (left, right) =>
        (allRuns.value
          ? ((resultData.value?.leaderboard.find(row => row.model.model_id === left.model.model_id)?.rank ?? Number.MAX_SAFE_INTEGER) -
             (resultData.value?.leaderboard.find(row => row.model.model_id === right.model.model_id)?.rank ?? Number.MAX_SAFE_INTEGER))
          : (left.rank ?? Number.MAX_SAFE_INTEGER) - (right.rank ?? Number.MAX_SAFE_INTEGER)) ||
        (left.model.model_id === right.model.model_id ? (right.completed_at ?? "").localeCompare(left.completed_at ?? "") : 0) ||
        left.model.display_name.localeCompare(right.model.display_name),
    ),
);
const { sortedRows, toggleSort, ariaSort } = useTableSort(rows, leaderboardSortAccessors);

const selectedBenchmarkCost = computed(() =>
  rows.value.reduce((total, row) => total + Number(row.total_cost_usd ?? 0), 0),
);

const selectedGuesserTime = computed(() =>
  rows.value.reduce(
    (total, row) =>
      total +
      Number(row.guesser_think_time_per_episode_ms ?? 0) * row.terminal_trials,
    0,
  ),
);

const summaryMetrics = computed<MetricGridItem[]>(() => [
  { key: "models", label: allRuns.value ? "Dated runs" : "Models", value: rows.value.length },
  {
    key: "episodes",
    label: "Rounds per model",
    value: rows.value[0]?.terminal_trials ?? 0,
  },
  {
    key: "spend",
    label: "Total benchmark cost",
    value: money(selectedBenchmarkCost.value),
  },
  {
    key: "time",
    label: "Total model time",
    value: duration(selectedGuesserTime.value),
  },
]);

const scoreDots = computed<ScoreDot[]>(() =>
  rows.value.map((row) =>
    leaderboardScoreDot(
      row,
      `Rank ${row.rank ?? "-"} · ${percent(row.success_rate)} solved`,
    ),
  ),
);

const openRun = (row: LeaderboardRow): void => {
  if (row.execution_id !== null) void router.push(runRoute(row.execution_id));
};
const scoreHistory = computed(() => resultHistory(rows.value, row => ({
  x: row.question_score,
  xDisplay: number(row.question_score),
  lower: row.question_score_confidence_interval?.lower,
  upper: row.question_score_confidence_interval?.upper,
})));

const { loading, error, reload } = usePublicationLoad(async () => {
  const [leaderboardDocument, manifestDocument] = await Promise.all([
    getLeaderboard(),
    getManifest(),
  ]);
  resultData.value = leaderboardDocument;
  manifest.value = manifestDocument;
}, undefined, initialLeaderboard !== null && initialManifest !== null);
</script>

<template>
  <div class="page results-view">
    <ResultsContent
      :loading="loading"
      loading-label="Loading official results"
      :error="error"
      @retry="reload"
      :empty="rows.length === 0"
    >
      <template #empty>
        <p class="eyebrow">Official comparison</p>
        <h2>No official results are available.</h2>
      </template>

        <MetricGrid
          class="results-summary"
          :items="summaryMetrics"
          label="Results summary"
          :max-columns="4"
          density="compact"
        />

        <section class="ranking-section" aria-labelledby="ranked-models-title">
          <header class="ranking-heading">
            <h2 id="ranked-models-title">{{ allRuns ? "Dated runs" : "Ranked models" }}</h2>
            <InfoPopover label="Ranking rules">
              <p>{{ questionScoreRankingRule }}</p>
              <p>The score includes failed rounds. Every subject has equal weight.</p>
            </InfoPopover>
            <p>{{ !allRuns && lead ? lead + " " : "" }}Lower question scores are better.</p>
            <a v-if="resultData?.subject_scores?.length" href="#subject-scores">
              Scores by subject ↓
            </a>
          </header>
          <ComparisonRankingTable
            class="results-table-wrap"
            variant="results-overview"
            label="Result comparison"
            :sort-direction="ariaSort"
            @sort="toggleSort"
          >
              <tbody>
                <tr
                  v-for="row in sortedRows"
                  :key="row.execution_id!"
                  :class="{
                    'result-row--clickable': row.execution_id !== null,
                    'result-row--navigable': row.execution_id !== null,
                    'is-leading': row.rank === 1,
                  }"
                  @click="openRun(row)"
                >
                  <td class="rank-column" data-label="Question rank"><RankBadge :rank="row.rank" v-bind="rankPresentation(row, rows)" /></td>
                  <td class="model-column" data-label="Model">
                    <ModelRunLink
                      v-if="row.execution_id !== null"
                      :to="modelSummaryRoute(row.model.model_id, row.execution_id)"
                      :name="row.model.display_name"
                      :meta="`${row.model.provider}${row.is_latest === false ? ' · Unranked' : ''}`"
                      :execution-id="row.execution_id"
                      :date="row.completed_at"
                    />
                    <strong v-else>{{ row.model.display_name }}</strong>
                    <small v-if="row.execution_id === null">{{ row.model.provider }}</small>
                  </td>
                  <td
                    class="primary-metric-column"
                    data-label="Question score"
                    data-numeric
                  >
                    <QuestionScore
                      :score="row.question_score"
                      :confidence-interval="row.question_score_confidence_interval"
                      variant="table"
                    />
                  </td>
                  <td class="success-column" data-label="Solved" data-numeric>
                    {{ percent(row.success_rate) }}
                  </td>
                  <td class="contract-column" data-label="Valid format" data-numeric>
                    {{
                      contractPercent(
                        row.contract?.compliance_rate ?? null,
                        row.contract?.violations ?? 0,
                      )
                    }}
                    <small v-if="row.contract?.status === 'breached'">
                      {{ formatCount(row.contract.violations, "violation") }}
                    </small>
                  </td>
                  <td class="cost-column" data-label="Guesser cost / round" data-numeric>
                    {{
                      row.guesser_cost_per_episode_usd === null
                        ? "-"
                        : moneyEpisode(row.guesser_cost_per_episode_usd)
                    }}
                  </td>
                  <td class="time-column" data-label="Model time / round" data-numeric>
                    {{
                      row.guesser_think_time_per_episode_ms === null
                        ? "-"
                        : duration(Number(row.guesser_think_time_per_episode_ms))
                    }}
                  </td>
                </tr>
              </tbody>
          </ComparisonRankingTable>

          <div class="mobile-result-list" aria-label="Result comparison">
            <MobileResultCard
              v-for="row in rows"
              :key="`mobile-${row.execution_id}`"
              :rank="row.rank ?? '-'"
              :rank-tied="rankPresentation(row, rows).tied"
              :rank-note="rankPresentation(row, rows).note"
              :name="row.model.display_name"
              :provider="row.model.provider"
              :execution-id="row.execution_id"
              :date="row.completed_at"
              :to="row.execution_id === null ? null : modelSummaryRoute(row.model.model_id, row.execution_id)"
              :metrics="[
                {
                  label: 'Question score',
                  value: number(row.question_score),
                },
                {
                  label: '95% CI',
                  value: confidenceIntervalLabel(
                    row.question_score_confidence_interval,
                  ),
                },
                { label: 'Solved', value: percent(row.success_rate) },
                {
                  label: 'Guesser cost / round',
                  value:
                    row.guesser_cost_per_episode_usd === null
                      ? '-'
                      : moneyEpisode(row.guesser_cost_per_episode_usd),
                },
              ]"
            />
          </div>

          <p v-if="hasScoreTies(rows)" class="results-note score-ranking-note">{{ questionScoreRankingRule }}</p>
        </section>

        <section v-if="!allRuns && otherRuns.length" class="other-runs" aria-labelledby="other-runs-title">
          <h2 id="other-runs-title">Other dated runs</h2>
          <p>These runs are outside the rankings for this edition.</p>
          <ul>
            <li v-for="row in otherRuns" :key="row.execution_id!">
              <RouterLink :to="runRoute(row.execution_id!)">
                {{ runLabel(row.model.display_name, row.completed_at) }}
              </RouterLink>
            </li>
          </ul>
        </section>

        <section
          id="score-chart" tabindex="-1"
          class="panel result-chart-panel comparison-panel"
          aria-labelledby="overview-chart-title"
        >
          <header class="panel-heading panel-heading--with-help">
            <div>
              <p class="eyebrow">Score distribution</p>
              <h2 id="overview-chart-title">Question score.</h2>
            </div>
            <p>{{ allRuns ? "Solid markers show the latest question score. Hollow markers show earlier dates on the same model row. Scores are never averaged across dates." : questionScoreChartSummary }}</p>
            <ResultHelp label="Score metric explanations">
              <InfoPopover label="Question score">
                <p>
                  The average number of questions the model needed, with every subject
                  weighted equally. Lower is better. A failed round receives the fixed
                  failure score.
                </p>
                <p>{{ questionScoreRankingRule }}</p>
              </InfoPopover>
              <InfoPopover label="CI width">
                <p>
                  The line shows the 95% confidence interval (CI) of the average score. A
                  narrower CI means more consistent results across repeated rounds on these
                  subjects.
                </p>
                <p v-if="!allRuns">
                  The side plot shows each CI width. Its three shaded bands split the shown
                  range into equal parts. They are a visual aid, not quality grades.
                </p>
                <p>
                  The CI describes uncertainty in the average, not the range of single
                  rounds.
                </p>
              </InfoPopover>
              <InfoPopover label="Solved and format">
                <p>
                  Solved is the share of scored rounds in which the model found the
                  subject. Failed rounds are already part of the question score. Valid
                  format is the share of model replies that used the required format.
                </p>
              </InfoPopover>
            </ResultHelp>
          </header>
          <RunHistoryChart v-if="allRuns" :items="scoreHistory" x-label="Question score" />
          <ScoreDotPlot
            v-else
            :items="scoreDots"
            :repeat-averages="repeatAverages"
            :repeat-averages-loading="repeatAveragesLoading"
            :repeat-averages-error="repeatAveragesError"
            @request-repeat-averages="loadRepeatAverages"
          />
        </section>

        <p class="results-note">
          The 95% CI comes from repeated rounds on this edition's subjects. It does not
          cover other subjects, model versions, or providers.
          <template v-if="!allRuns">The three color bands divide the range of CI widths into
          equal parts. They show uncertainty in the average score.</template>
          {{ " " }}<RouterLink :to="editionRoute('models')">All models, A to Z →</RouterLink>
        </p>
        <SubjectScoreTable
          v-if="manifest && resultData?.subject_scores?.length"
          :scores="resultData.subject_scores"
          :model-count="resultData.leaderboard.filter(row => row.rank !== null).length"
          :failure-score="manifest.active_cohort.max_questions + manifest.score_policy.failure_penalty_offset"
          :edition-id="manifest.edition_id"
        />
    </ResultsContent>
  </div>
</template>

<style scoped>
.results-summary {
  margin-bottom: 1rem;
}

.results-summary :deep(> div) {
  padding: 0.8rem 1rem;
}

.results-summary :deep(dt) {
  font-size: 0.6875rem;
  letter-spacing: 0.055em;
}

.results-summary :deep(dd) {
  margin-top: 0.35rem;
  font-family: var(--font-body);
  font-size: 1.4rem;
  font-weight: var(--font-weight-semibold);
  letter-spacing: -0.025em;
  line-height: 1.15;
}

.ranking-section {
  margin-bottom: 2rem;
}

.ranking-heading {
  display: grid;
  grid-template-columns: 1fr auto auto;
  gap: 0 1rem;
  align-items: center;
  padding: 0 0 0.9rem;
}

.ranking-heading p { grid-column: 1 / -1; }
.ranking-heading a { grid-area: 1 / 2; }
.ranking-heading :deep(.info-popover) { grid-area: 1 / 3; }

.ranking-heading h2,
.other-runs h2 {
  margin: 0;
  font-size: 1.125rem;
  font-weight: var(--font-weight-semibold);
  letter-spacing: -0.02em;
  line-height: 1.4;
}

.ranking-heading p,
.other-runs p {
  margin: 0.25rem 0 0;
  color: var(--text-secondary);
  font-size: 0.8125rem;
  line-height: 1.5;
}

.ranking-heading a,
.other-runs a {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  color: var(--blue-ink);
  font-size: var(--text-small);
  font-weight: var(--font-weight-semibold);
  text-underline-offset: 0.2em;
}

.other-runs { margin-bottom: 2rem; }
.other-runs ul {
  display: flex;
  flex-wrap: wrap;
  gap: 0 1.5rem;
  padding: 0;
  margin: 0.25rem 0 0;
  list-style: none;
}

.ranking-heading :deep(.info-popover) {
  flex-shrink: 0;
  color: var(--blue-ink);
}

.ranking-heading :deep(.info-popover-trigger) {
  font-size: 0.8125rem;
}

.results-table-wrap { margin-top: 0; }

.results-table-wrap :deep(.ranking-table th) {
  padding-block: 0.75rem;
  background: var(--surface-page);
  font-size: 0.6875rem;
  letter-spacing: 0.055em;
}

.results-table-wrap :deep(.ranking-table td) {
  padding-block: 0.65rem;
}

.results-table-wrap :deep(.primary-metric-column) {
  background: var(--surface-accent-soft);
  box-shadow: none;
}

.results-table-wrap :deep(th.primary-metric-column) {
  background: var(--surface-accent-soft);
  box-shadow: inset 0 2px 0 var(--blue);
}

.results-table-wrap :deep(.is-leading) {
  background: color-mix(in srgb, var(--surface-accent-soft) 42%, var(--surface-raised));
}

.results-table-wrap :deep(.model-run-link-name) {
  color: var(--text-primary);
  font-weight: var(--font-weight-semibold);
}

.results-table-wrap :deep(.model-run-link-chevron) { opacity: 0.45; }
.results-table-wrap :deep(.model-run-link:hover .model-run-link-chevron) { opacity: 1; }

.ranking-section > .mobile-result-list { margin-top: 0; }

.ranking-section :deep(.mobile-result-identity strong) {
  color: var(--text-primary);
  font-weight: var(--font-weight-semibold);
}

.ranking-section :deep(.mobile-result-primary strong) {
  color: var(--blue-ink);
  font-family: var(--font-body);
  font-size: 1.125rem;
  font-weight: var(--font-weight-semibold);
  letter-spacing: -0.02em;
}

.score-ranking-note {
  margin: 0.75rem 0 0;
  font-size: 0.75rem;
  line-height: 1.5;
}

.comparison-panel { margin-bottom: 1rem; }

.comparison-panel > .panel-heading {
  grid-template-areas: "title help" "text text";
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 0.65rem 1.5rem;
  align-items: center;
  padding: 1.25rem 1.5rem;
}

.comparison-panel > .panel-heading h2 {
  font-family: var(--font-body);
  font-size: 1.125rem;
  font-weight: var(--font-weight-semibold);
  letter-spacing: -0.02em;
  line-height: 1.4;
}

.comparison-panel > .panel-heading .eyebrow {
  margin-bottom: 0.2rem;
  font-size: 0.625rem;
  letter-spacing: 0.06em;
}

.comparison-panel > .panel-heading > p {
  max-width: 80ch;
  font-size: 0.8125rem;
  line-height: 1.6;
}

.comparison-panel > .panel-heading > .result-help {
  align-self: center;
  padding-left: 0;
  border-left: 0;
}

.comparison-panel :deep(.result-help-items) {
  display: flex;
  flex-wrap: wrap;
  gap: 0.25rem 1rem;
}

.comparison-panel :deep(.info-popover-trigger) { font-size: 0.75rem; }

.comparison-panel :deep(.score-dot-plot) { padding: 0 1.25rem 1.25rem; }

@media (max-width: 760px) {
  .results-summary { margin-bottom: 1rem; }
  .results-summary :deep(> div) { padding: 0.7rem 0.8rem; }
  .results-summary :deep(dd) { font-size: 1.25rem; }

  .ranking-heading { grid-template-columns: 1fr auto; gap: 0 0.5rem; }
  .ranking-heading :deep(.info-popover) { grid-area: 1 / 2; }
  .ranking-heading a { grid-area: auto / 1 / auto / -1; justify-self: start; }

  .ranking-heading :deep(.info-popover-trigger) { font-size: 0.75rem; }
  .ranking-section { margin-bottom: 1.5rem; }

  .comparison-panel > .panel-heading {
    grid-template-areas: "title" "text" "help";
    grid-template-columns: minmax(0, 1fr);
    gap: 0.5rem;
    padding: 1rem;
  }

  .comparison-panel :deep(.score-dot-plot) { padding: 0 0.35rem 0.75rem; }
}
</style>
