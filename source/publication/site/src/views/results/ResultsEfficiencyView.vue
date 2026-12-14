<script setup lang="ts">
import { runLabel, useRunSelection } from "@/lib/run-selection";
import { computed, ref } from "vue";

import EfficiencyScatter, {
  type EfficiencyPoint,
} from "@/components/EfficiencyScatter.vue";
import EfficiencyMarkerLegend from "@/components/EfficiencyMarkerLegend.vue";
import InfoPopover from "@/components/InfoPopover.vue";
import MetricBars from "@/components/MetricBars.vue";
import RunHistoryChart from "@/components/RunHistoryChart.vue";
import { resultHistory } from "@/lib/run-history-chart";
import MetricDefinitionCard from "@/components/MetricDefinitionCard.vue";
import MetricGrid, { type MetricGridItem } from "@/components/MetricGrid.vue";
import MobileResultCard from "@/components/MobileResultCard.vue";
import RankingTable from "@/components/RankingTable.vue";
import RankingDataRow from "@/components/RankingDataRow.vue";
import ResultHelp from "@/components/ResultHelp.vue";
import ResultsContent from "@/components/ResultsContent.vue";
import SortButton from "@/components/SortButton.vue";
import TableHeaderStack from "@/components/TableHeaderStack.vue";
import { moneyEpisode, number, percent } from "@/lib/format";
import { leaderboardSortAccessors, useTableSort } from "@/lib/use-table-sort";
import { usePageRouteContext } from "@/lib/route-context";
import PublicationTime from "@/components/PublicationTime.vue";
import { comparisonRoute, runRoute, modelSummaryRoute } from "@/lib/route-location";
import type { LeaderboardRow } from "@/lib/types";
import { useLeaderboardResults } from "@/lib/use-leaderboard-results";

const { leaderboard, allRows, loading, error, reload, openRun } = useLeaderboardResults();
const { allRuns } = useRunSelection();
const expandedChartDialog = ref<HTMLDialogElement | null>(null);
const expandedChartOpen = ref(false);

const openExpandedChart = (): void => {
  const dialog = expandedChartDialog.value;
  if (dialog === null || dialog.open) return;
  dialog.showModal();
  expandedChartOpen.value = true;
};

const closeExpandedChart = (): void => {
  expandedChartDialog.value?.close();
};

const handleExpandedChartClose = (): void => {
  expandedChartOpen.value = false;
};

usePageRouteContext({
  title: "Efficiency results",
  description: "Compare question score and cost on a shared 0-to-1 scale.",
});

const idealDistanceRank = (row: LeaderboardRow): number | null =>
  row.ideal_distance_rank ?? row.efficiency_rank;

const ranked = computed(() =>
  leaderboard.value
    .filter(
      (row) => idealDistanceRank(row) !== null && row.ideal_distance_score !== null,
    )
    .sort(
      (left, right) =>
        (idealDistanceRank(left) ?? Number.MAX_SAFE_INTEGER) -
          (idealDistanceRank(right) ?? Number.MAX_SAFE_INTEGER) ||
        left.model.display_name.localeCompare(right.model.display_name),
    ),
);

const { sortedRows: sortedRanked, toggleSort, ariaSort } = useTableSort(ranked, {
  ...leaderboardSortAccessors,
  distance: (row) => (row.ideal_distance_score === null ? null : Number(row.ideal_distance_score)),
  pareto: (row) => (row.pareto_efficient ? 0 : 1),
  rank: (row) => row.rank,
});

const earlier = computed(() => leaderboard.value.filter(row => row.is_latest === false));
const latestExecution = (row: LeaderboardRow): string | undefined => leaderboard.value.find(item => item.is_latest !== false && item.model.model_id === row.model.model_id)?.execution_id ?? undefined;

const unranked = computed(() =>
  leaderboard.value.filter((row) => row.is_latest !== false && idealDistanceRank(row) === null),
);

const paretoCount = computed(
  () => ranked.value.filter((row) => row.pareto_efficient).length,
);

const costRange = computed(() => {
  const costs = ranked.value
    .map((row) => Number(row.guesser_cost_per_episode_usd))
    .filter((cost) => Number.isFinite(cost) && cost > 0);
  if (costs.length < 2) return null;
  return Math.max(...costs) / Math.min(...costs);
});

const summaryMetrics = computed<MetricGridItem[]>(() => [
  { key: "models", label: "Models", value: ranked.value.length },
  {
    key: "range",
    label: "Guesser cost range",
    value: costRange.value === null ? "-" : `${number(costRange.value, 0)}×`,
  },
  {
    key: "pareto",
    label: "Pareto-efficient",
    value: `${paretoCount.value} of ${ranked.value.length}`,
    tone: "accent",
  },
  {
    key: "most-efficient",
    label: "Most efficient",
    value: ranked.value[0]?.model.display_name ?? "-",
  },
]);

const efficiencyBars = computed(() =>
  ranked.value.map((row) => ({
    label: runLabel(row.model.display_name, row.completed_at),
    value: Number(row.ideal_distance_score),
    display: number(row.ideal_distance_score, 3),
    detail: `${number(row.normalized_question_score, 3)} scaled question score · ${number(
      row.normalized_guesser_cost,
      3,
    )} scaled cost`,
    link:
      row.execution_id === null ? undefined : `/runs/${row.execution_id}/`,
  })),
);

const efficiencyPoints = computed<EfficiencyPoint[]>(() =>
  ranked.value.map((row) => ({
    label: runLabel(row.model.display_name, row.completed_at),
    rank: idealDistanceRank(row) ?? 0,
    cost: Number(row.guesser_cost_per_episode_usd ?? 0),
    costDisplay: moneyEpisode(row.guesser_cost_per_episode_usd),
    score: Number(row.question_score ?? 0),
    scoreDisplay: number(row.question_score),
    normalizedCost: Number(row.normalized_guesser_cost ?? 0),
    normalizedScore: Number(row.normalized_question_score ?? 0),
    distanceDisplay: number(row.ideal_distance_score, 3),
    paretoEfficient: row.pareto_efficient,
    link:
      row.execution_id === null ? undefined : `/runs/${row.execution_id}/`,
  })),
);

const efficiencyHistory = computed(() => resultHistory(
  [...ranked.value, ...allRows.value.filter(row=>row.is_latest===false)]
    .filter(row=>row.guesser_cost_per_episode_usd!==null && Number(row.guesser_cost_per_episode_usd)>0),
  row=>({x:row.guesser_cost_per_episode_usd,xDisplay:moneyEpisode(row.guesser_cost_per_episode_usd),y:row.question_score,yDisplay:number(row.question_score)}),
));
</script>

<template>
  <div class="page results-view">
    <ResultsContent
      :loading="loading"
      loading-label="Loading efficiency results"
      :error="error"
      @retry="reload"
      :empty="ranked.length === 0"
    >
      <template #empty>
        <p class="eyebrow">Cost efficiency</p>
        <h2>No models can be ranked.</h2>
        <p>
          A model needs a question score and a recorded Guesser cost above zero to be
          ranked.
        </p>
      </template>

          <MetricGrid
            class="results-summary"
            :items="summaryMetrics"
            label="Efficiency summary"
            :max-columns="4"
          />

          <section
            class="panel result-chart-panel efficiency-panel"
            aria-labelledby="efficiency-title"
          >
            <header class="panel-heading panel-heading--with-help">
              <div>
                <p class="eyebrow">Official efficiency ranking</p>
                <h2 id="efficiency-title">Distance from the lower-left ideal.</h2>
              </div>
              <p>
                Question score and Guesser cost are each scaled from 0 (best among these
                models) to 1 (worst). The ranking weights both equally and measures the
                distance from the best possible point. Lower is better.
              </p>
              <ResultHelp label="Efficiency ranking explanations">
                <InfoPopover label="Ideal distance">
                  <p>
                    0 means the lowest question score and the lowest Guesser cost. The
                    maximum is 1.414. Values change when models are added or removed.
                  </p>
                </InfoPopover>
              </ResultHelp>
            </header>
            <MetricBars
              :items="efficiencyBars"
              direction-label="Distance on the shared scale · lower is better"
              color="efficiency"
            />
            <p v-if="allRuns" class="results-note">Only the latest run per model is ranked here. Earlier dates appear on the actual-cost map below.</p>
          </section>

          <section
            class="tradeoff-panel panel-frame"
            aria-labelledby="tradeoff-title"
          >
            <div class="tradeoff-layout">
              <header class="tradeoff-copy">
                <p class="eyebrow">Trade-off map</p>
                <h3 id="tradeoff-title">{{ allRuns ? 'Cost and question score across dates.' : 'Cost and question score on a shared scale.' }}</h3>
                <p v-if="allRuns">Actual recorded Guesser cost per round and question score. Earlier dates share these axes and do not receive current efficiency ranks.</p>
                <p v-else>
                  Both axes use the same 0-to-1 scale. Dashed curves connect points at
                  equal distance from the lower-left corner.
                </p>
                <ResultHelp v-if="!allRuns" label="Trade-off map explanation">
                  <InfoPopover label="Trade-off map">
                    <p>
                      Axis labels and tooltips show the actual question score and Guesser
                      cost per round.
                    </p>
                  </InfoPopover>
                </ResultHelp>
                <EfficiencyMarkerLegend v-if="!allRuns" />
                <button
                  class="button button-secondary chart-expand-button"
                  type="button"
                  aria-haspopup="dialog"
                  @click="openExpandedChart"
                >
                  Expand graph
                  <span class="chart-expand-icon" aria-hidden="true">↗</span>
                </button>
              </header>
              <div class="tradeoff-visual">
                <RunHistoryChart v-if="allRuns" :items="efficiencyHistory" mode="scatter" x-label="Guesser cost per round ($)" y-label="Question score" value-format="episode-cost" color="efficiency" />
                <EfficiencyScatter v-else :items="efficiencyPoints" />
              </div>
            </div>
          </section>

          <dialog
            ref="expandedChartDialog"
            class="expanded-chart-dialog"
            aria-labelledby="expanded-tradeoff-title"
            aria-describedby="expanded-tradeoff-description"
            @close="handleExpandedChartClose"
          >
            <div class="expanded-chart-layout">
              <header class="expanded-chart-copy">
                <div>
                  <p class="eyebrow">Expanded trade-off map</p>
                  <h2 id="expanded-tradeoff-title">
                    {{ allRuns ? 'Cost and question score across dates.' : 'Cost and question score on a shared scale.' }}
                  </h2>
                </div>
                <p id="expanded-tradeoff-description">
                  {{ allRuns ? 'Lower-left is better. Each date keeps its own recorded cost and score.' : 'Lower-left is better. Curves show equal distance from the ideal.' }}
                </p>
                <div class="expanded-chart-legend">
                  <EfficiencyMarkerLegend v-if="!allRuns" />
                </div>
                <button
                  class="button button-secondary expanded-chart-close"
                  type="button"
                  @click="closeExpandedChart"
                >
                  Close expanded graph
                </button>
              </header>
              <div class="expanded-chart-visual">
                <RunHistoryChart v-if="expandedChartOpen && allRuns" :items="efficiencyHistory" mode="scatter" x-label="Guesser cost per round ($)" y-label="Question score" value-format="episode-cost" color="efficiency" />
                <EfficiencyScatter
                  v-else-if="expandedChartOpen"
                  :items="efficiencyPoints"
                  expanded
                />
              </div>
            </div>
          </dialog>

          <RankingTable
            label="Efficiency ranking"
            min-width="64rem"
            table-class="efficiency-results-table"
          >
              <colgroup>
                <col class="efficiency-col--rank" />
                <col class="efficiency-col--model" />
                <col class="efficiency-col--distance" />
                <col class="efficiency-col--pareto" />
                <col class="efficiency-col--question-rank" />
                <col class="efficiency-col--question-score" />
                <col class="efficiency-col--cost" />
                <col class="efficiency-col--success" />
              </colgroup>
              <thead>
                <tr>
                  <th class="rank-column">
                    <span aria-hidden="true">#</span>
                    <span class="visually-hidden">Ideal-distance rank</span>
                  </th>
                  <th class="model-column" :aria-sort="ariaSort('model')">
                    <SortButton :labels="['Model']" :direction="ariaSort('model')" @sort="toggleSort('model')" />
                  </th>
                  <th data-numeric :aria-sort="ariaSort('distance')">
                    <SortButton :labels="['Ideal', 'distance']" :direction="ariaSort('distance')" @sort="toggleSort('distance')" />
                  </th>
                  <th class="pareto-column">
                    <TableHeaderStack first="Pareto" second="efficient" centered />
                  </th>
                  <th data-numeric :aria-sort="ariaSort('rank')">
                    <SortButton :labels="['Question', 'rank']" :direction="ariaSort('rank')" @sort="toggleSort('rank')" />
                  </th>
                  <th data-numeric :aria-sort="ariaSort('score')">
                    <SortButton :labels="['Question', 'score']" :direction="ariaSort('score')" @sort="toggleSort('score')" />
                  </th>
                  <th data-numeric :aria-sort="ariaSort('cost')">
                    <SortButton :labels="['Guesser cost', 'per round']" :direction="ariaSort('cost')" @sort="toggleSort('cost')" />
                  </th>
                  <th data-numeric :aria-sort="ariaSort('success')">
                    <SortButton :labels="['Solved']" :direction="ariaSort('success')" @sort="toggleSort('success')" />
                  </th>
                </tr>
              </thead>
              <tbody>
                <RankingDataRow
                  v-for="row in sortedRanked"
                  :key="row.execution_id!"
                  :class="{
                    'result-row--clickable': row.execution_id !== null,
                    'result-row--navigable': row.execution_id !== null,
                  }"
                  :rank="idealDistanceRank(row)"
                  :name="row.model.display_name"
                  :meta="row.model.provider"
                  :execution-id="row.execution_id"
                  :date="row.completed_at"
                  :to="
                    row.execution_id === null ? null : modelSummaryRoute(row.model.model_id, row.execution_id)
                  "
                  @click="openRun(row)"
                >
                  <td data-numeric>
                    {{ number(row.ideal_distance_score, 3) }}
                  </td>
                  <td class="pareto-column">
                    <span v-if="row.pareto_efficient" class="pareto-badge">
                      Yes
                    </span>
                    <span v-else aria-hidden="true">-</span>
                  </td>
                  <td data-numeric>{{ row.rank ?? "-" }}</td>
                  <td data-numeric>{{ number(row.question_score) }}</td>
                  <td data-numeric>
                    {{ moneyEpisode(row.guesser_cost_per_episode_usd) }}
                  </td>
                  <td data-numeric>{{ percent(row.success_rate) }}</td>
                </RankingDataRow>
              </tbody>
          </RankingTable>

          <div class="mobile-result-list" aria-label="Efficiency ranking">
            <MobileResultCard
              v-for="row in ranked"
              :key="`mobile-${row.execution_id}`"
              :rank="idealDistanceRank(row) ?? '-'"
              :name="row.model.display_name"
              :provider="row.model.provider"
              :execution-id="row.execution_id"
              :date="row.completed_at"
              :to="row.execution_id === null ? null : modelSummaryRoute(row.model.model_id, row.execution_id)"
              :metrics="[
                {
                  label: 'Ideal distance',
                  value: number(row.ideal_distance_score, 3),
                },
                { label: 'Pareto-efficient', value: row.pareto_efficient ? 'Yes' : 'No' },
                { label: 'Question score', value: number(row.question_score) },
                {
                  label: 'Guesser cost / round',
                  value: moneyEpisode(row.guesser_cost_per_episode_usd),
                },
              ]"
            />
          </div>

          <p v-if="leaderboard.some(row => row.is_latest === false)" class="results-note">Efficiency ranks use the latest run of each model as their reference set. Earlier dates keep their recorded score and cost in Compare and their complete run reports.</p>
          <p v-if="unranked.length > 0" class="results-note">
            {{ unranked.length }} model{{ unranked.length === 1 ? " is" : "s are" }}
            not ranked because a question score or a Guesser cost above zero is
            missing.
          </p>

          <section v-if="earlier.length" class="earlier-efficiency" aria-label="Other dated runs">
            <h3>Other dated runs</h3>
            <p>Recorded scores and model costs. Current normalized efficiency ranks apply to the latest dates only.</p>
            <div class="table-wrap"><table class="data-table stacked-table"><thead><tr><th>Model</th><th>Completed</th><th>Question score</th><th>Model cost / round</th><th>Compare</th></tr></thead>
              <tbody><tr v-for="row in earlier" :key="row.execution_id!">
                <th scope="row"><RouterLink :to="runRoute(row.execution_id!)">{{ row.model.display_name }}</RouterLink></th>
                <td><span class="cell-label">Completed</span><PublicationTime v-if="row.completed_at" :value="row.completed_at" date-only /></td>
                <td><span class="cell-label">Score</span>{{ number(row.question_score) }}</td>
                <td><span class="cell-label">Cost / round</span>{{ moneyEpisode(row.guesser_cost_per_episode_usd) }}</td>
                <td><RouterLink v-if="latestExecution(row)" :to="comparisonRoute([row.execution_id!, latestExecution(row)!], undefined, row.execution_id!)">Compare with latest →</RouterLink>
                  <RouterLink v-else :to="comparisonRoute([row.execution_id!])">Compare this run →</RouterLink></td>
              </tr></tbody>
            </table></div>
          </section>

          <MetricDefinitionCard
            title="Distance from the lowest score and cost."
            formula="√(scaled question score² + scaled Guesser cost²)"
            interpretation="Both measures use a 0-to-1 scale and have equal weight. Lower is better."
            detail-summary="Steps and limits"
          >
            <ol>
              <li>
                Scale question score as (value − lowest) ÷ (highest − lowest) across the
                compared models.
              </li>
              <li>
                Scale Guesser cost per round with the same calculation.
              </li>
              <li>Measure straight-line distance from (0, 0). Lower is better.</li>
            </ol>
            <p class="metric-example">
              <strong>
                A model with scaled question score 0.06 and scaled cost 0.08
                has distance √(0.06² + 0.08²) = 0.10.
              </strong>
            </p>
            <p>
              The question score includes the fixed score for failed rounds.
            </p>
            <p>
              Adding or removing a model can change every scaled value and rank.
            </p>
          </MetricDefinitionCard>
    </ResultsContent>
  </div>
</template>

<style scoped>
.efficiency-panel,
.tradeoff-panel {
  margin-bottom: var(--results-section-gap);
}

.tradeoff-panel {
  overflow: hidden;
}

.tradeoff-layout {
  display: grid;
}

.tradeoff-copy {
  display: grid;
  gap: 1rem;
  align-content: start;
  padding: clamp(1.2rem, 2.5vw, 2rem);
  border-bottom: var(--rule-default);
}

.tradeoff-copy .eyebrow,
.tradeoff-copy h3,
.tradeoff-copy > p {
  margin: 0;
}

.tradeoff-copy h3,
.expanded-chart-copy h2 {
  font-family: var(--font-display);
  font-size: var(--text-card-title);
  font-weight: var(--font-weight-medium);
  letter-spacing: -0.035em;
  line-height: 1;
}

.tradeoff-copy > p,
.expanded-chart-copy > p {
  color: var(--muted);
  font-size: var(--text-small);
  line-height: 1.55;
}

.tradeoff-copy .result-help {
  padding-block: 0.25rem 0.85rem;
  border-bottom: var(--rule-subtle);
}

.chart-expand-button,
.expanded-chart-close {
  width: max-content;
  max-width: 100%;
}

.chart-expand-button {
  margin-top: 0.35rem;
  padding-inline: 0;
  border: 0;
  border-bottom: 1px solid color-mix(in srgb, currentColor 34%, transparent);
  border-radius: 0;
  color: var(--muted);
  background: transparent;
  box-shadow: none;
  font-size: var(--text-micro);
  letter-spacing: 0.015em;
}

.chart-expand-button:hover {
  border-bottom-color: currentColor;
  color: var(--result-accent-ink);
  background: transparent;
}

.chart-expand-icon {
  margin-left: 0.2rem;
  font-size: 0.85em;
}

.tradeoff-visual,
.expanded-chart-visual {
  min-width: 0;
}

.expanded-chart-dialog {
  width: min(96vw, 1740px);
  max-width: none;
  height: min(94dvh, 1000px);
  max-height: none;
  padding: 0;
  overflow: hidden;
  border: var(--rule-strong);
  background: var(--surface-raised);
  color: var(--ink);
}

.expanded-chart-dialog::backdrop {
  background: rgb(12 17 27 / 78%);
}

.expanded-chart-layout {
  display: grid;
  grid-template-columns: minmax(15rem, 18rem) minmax(0, 1fr);
  height: 100%;
}

.expanded-chart-copy {
  display: flex;
  flex-direction: column;
  gap: 1.2rem;
  padding: clamp(1.3rem, 2.5vw, 2.25rem);
  overflow: auto;
  border-right: var(--rule-default);
}

.expanded-chart-copy .eyebrow,
.expanded-chart-copy h2,
.expanded-chart-copy > p {
  margin: 0;
}

.expanded-chart-close {
  margin-top: auto;
}

.expanded-chart-visual {
  overflow: auto;
}

@media (min-width: 1100px) {
  .tradeoff-layout {
    grid-template-columns: minmax(17rem, 22rem) minmax(0, 1fr);
  }

  .tradeoff-copy {
    border-right: var(--rule-default);
    border-bottom: 0;
  }
}

@media (max-width: 760px) {
  .tradeoff-panel {
    margin-bottom: 2rem;
    overflow: hidden;
    border: var(--rule-default);
    background: var(--surface-raised);
  }

  .tradeoff-layout {
    gap: 0;
  }

  .tradeoff-copy,
  .tradeoff-visual {
    border: 0;
    background: transparent;
  }

  .tradeoff-copy {
    border-bottom: var(--rule-default);
  }

  .expanded-chart-dialog {
    width: 100vw;
    height: 100dvh;
    margin: 0;
    overflow: hidden;
    border: 0;
  }

  .expanded-chart-layout {
    grid-template-columns: 1fr;
    grid-template-rows: auto minmax(0, 1fr);
    height: 100%;
    min-height: 0;
  }

  .expanded-chart-copy {
    display: grid;
    grid-template-areas:
      "title close"
      "description description";
    grid-template-columns: minmax(0, 1fr) auto;
    gap: 0.4rem 0.75rem;
    align-items: start;
    padding: max(0.8rem, env(safe-area-inset-top))
      max(1rem, env(safe-area-inset-right)) 0.8rem
      max(1rem, env(safe-area-inset-left));
    overflow: visible;
    border-right: 0;
    border-bottom: var(--rule-default);
  }

  .expanded-chart-copy > div:first-child {
    grid-area: title;
  }

  .expanded-chart-copy .eyebrow,
  .expanded-chart-legend {
    display: none;
  }

  .expanded-chart-copy h2 {
    font-size: clamp(1.15rem, 5vw, 1.4rem);
    line-height: 1.05;
  }

  .expanded-chart-copy > p {
    grid-area: description;
    font-size: var(--text-micro);
    line-height: 1.4;
  }

  .expanded-chart-close {
    grid-area: close;
    min-height: 44px;
    margin: 0;
  }

  .expanded-chart-visual {
    display: grid;
    min-height: 0;
    align-items: center;
    overflow: hidden;
  }
}

@media (max-width: 620px) {
  .mobile-result-list {
    margin-top: 0;
  }
}

:deep(.efficiency-results-table) {
  table-layout: fixed;
}

:deep(.efficiency-results-table .rank-column),
:deep(.efficiency-results-table .model-column) {
  width: auto;
  min-width: 0;
}

:deep(.efficiency-results-table .efficiency-col--rank) {
  width: 4%;
}

:deep(.efficiency-results-table .efficiency-col--model) {
  width: 25%;
}

:deep(.efficiency-results-table .efficiency-col--distance) {
  width: 10%;
}

:deep(.efficiency-results-table .efficiency-col--pareto) {
  width: 10%;
}

:deep(.efficiency-results-table .efficiency-col--question-rank) {
  width: 11%;
}

:deep(.efficiency-results-table .efficiency-col--question-score) {
  width: 12%;
}

:deep(.efficiency-results-table .efficiency-col--cost) {
  width: 18%;
}

:deep(.efficiency-results-table .efficiency-col--success) {
  width: 10%;
}

:deep(.efficiency-results-table .pareto-column) {
  padding-inline: 0.5rem;
  text-align: center;
}

.table-header-stack--center {
  align-items: center;
}

.pareto-badge {
  display: inline-flex;
  align-items: center;
  min-height: 1.6rem;
  padding: 0.15rem 0.45rem;
  border: 1px solid var(--result-accent);
  border-radius: 999px;
  color: var(--result-accent-ink);
  background: var(--result-accent-soft);
  font-size: var(--text-micro);
  font-weight: var(--font-weight-bold);
}

:deep(.empty-state p:last-child) {
  max-width: 40rem;
  color: var(--muted);
  line-height: 1.65;
}

</style>
