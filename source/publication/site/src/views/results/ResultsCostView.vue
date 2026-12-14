<script setup lang="ts">
import { runLabel, useRunSelection } from "@/lib/run-selection";
import { computed } from "vue";

import InfoPopover from "@/components/InfoPopover.vue";
import MetricBars from "@/components/MetricBars.vue";
import RunHistoryChart from "@/components/RunHistoryChart.vue";
import { runHistory } from "@/lib/run-history-chart";
import MetricGrid, { type MetricGridItem } from "@/components/MetricGrid.vue";
import MobileResultCard from "@/components/MobileResultCard.vue";
import OfficialRunRankingRow from "@/components/OfficialRunRankingRow.vue";
import RankingTable from "@/components/RankingTable.vue";
import ResultHelp from "@/components/ResultHelp.vue";
import ResultsContent from "@/components/ResultsContent.vue";
import StackedMetricBars, {
  type StackedBarRow,
  type StackedBarSegment,
} from "@/components/StackedMetricBars.vue";
import SortButton from "@/components/SortButton.vue";
import { readChartTheme } from "@/lib/chart-theme";
import { money, moneyEpisode, percent } from "@/lib/format";
import { usePageRouteContext } from "@/lib/route-context";
import { modelSummaryRoute } from "@/lib/route-location";
import type { PublicRunSummary } from "@/lib/types";
import { useOfficialRunData } from "@/lib/use-official-run-data";
import { useTableSort } from "@/lib/use-table-sort";

const { documents, allDocuments, latestDocuments, loading, error, reload, providerFor, openRun } =
  useOfficialRunData();

const { allRuns } = useRunSelection();

usePageRouteContext({
  title: "Cost results",
  description: "Compare recorded Deep20Bench run costs by model and component.",
});

const runs = computed(() =>
  documents.value
    .map((document) => document.run)
    .sort(
      (left, right) =>
        Number(left.totals.costs_usd.total) - Number(right.totals.costs_usd.total) ||
        left.model_name.localeCompare(right.model_name),
    ),
);

const guesserRuns = computed(() =>
  [...runs.value].sort(
    (left, right) =>
      Number(left.totals.costs_usd.guesser) -
        Number(right.totals.costs_usd.guesser) ||
      left.model_name.localeCompare(right.model_name),
  ),
);

const totalSpend = computed(() =>
  runs.value.reduce((sum, run) => sum + Number(run.totals.costs_usd.total), 0),
);

const guesserSpend = computed(() =>
  runs.value.reduce((sum, run) => sum + Number(run.totals.costs_usd.guesser), 0),
);

const supportShare = computed(() =>
  totalSpend.value > 0
    ? String((totalSpend.value - guesserSpend.value) / totalSpend.value)
    : null,
);

const excludedRepairCost = (run: PublicRunSummary): number =>
  Number(run.totals.excluded_repair?.cost_usd ?? 0);

const mobileCostMetrics = (run: PublicRunSummary) => {
  const metrics = [
    {
      label: "Guesser cost / round",
      value: moneyEpisode(run.comparison.guesser_cost_per_episode_usd),
    },
    {
      label: "Benchmark cost / round",
      value: moneyEpisode(run.comparison.full_cost_per_episode_usd),
    },
    { label: "Benchmark run cost", value: money(run.totals.costs_usd.total) },
  ];
  if (excludedRepairCost(run) > 0) {
    metrics.push({
      label: "Rerun cost (excluded)",
      value: money(excludedRepairCost(run)),
    });
  }
  return metrics;
};

const summaryMetrics = computed<MetricGridItem[]>(() => [
  { key: "runs", label: allRuns.value ? "Dated runs" : "Models", value: runs.value.length },
  {
    key: "spend",
    label: "Total benchmark cost",
    value: money(totalSpend.value),
  },
  {
    key: "guesser",
    label: "Total Guesser cost",
    value: money(guesserSpend.value),
    tone: "accent",
  },
  {
    key: "support",
    label: "Answer-checking share",
    value: percent(supportShare.value),
  },
]);

const guesserCostBars = computed(() =>
  guesserRuns.value.map((run) => ({
    label: runLabel(run.model_name, run.completed_at),
    value: Number(run.totals.costs_usd.guesser),
    display: money(run.totals.costs_usd.guesser),
    link: `/runs/${run.execution_id}/`,
  })),
);

const chartTheme = readChartTheme();
const roleColors = chartTheme.roles;
const adjudicationRows = [
  { key: "reviewer", label: "Reviewer" },
  { key: "judge", label: "Judge" },
  { key: "validator", label: "Validator" },
] as const;
const componentRows = [
  { key: "guesser", label: "Guesser", color: roleColors.guesser },
  { key: "primary_oracle", label: "Oracle", color: roleColors.oracle },
  {
    key: "adjudication",
    label: "Other answer checks",
    color: chartTheme.confidenceWidth.neutral,
  },
] as const;

const stackedSegments: StackedBarSegment[] = componentRows.map((component) => ({
  label: component.label,
  color: component.color,
}));

const componentValue = (
  run: PublicRunSummary,
  key: (typeof componentRows)[number]["key"],
): number =>
  key === "adjudication"
    ? adjudicationRows.reduce(
        (sum, component) => sum + Number(run.totals.costs_usd[component.key]),
        0,
      )
    : Number(run.totals.costs_usd[key]);

const stackedRows = computed<StackedBarRow[]>(() =>
  runs.value.map((run) => ({
    label: runLabel(run.model_name, run.completed_at),
    display: money(run.totals.costs_usd.total),
    values: componentRows.map((component) =>
      componentValue(run, component.key),
    ),
    details: componentRows.map((component) =>
      money(componentValue(run, component.key)),
    ),
    breakdown: adjudicationRows.map((component) => ({
      label: component.label,
      display: money(run.totals.costs_usd[component.key]),
    })),
    link: `/runs/${run.execution_id}/`,
  })),
);

const costBand = (index: number): "good" | "middle" | "bad" => {
  const position = runs.value.length <= 1 ? 0.5 : index / (runs.value.length - 1);
  if (position <= 1 / 3) return "good";
  if (position >= 2 / 3) return "bad";
  return "middle";
};
const latestIds = computed(() => new Set(latestDocuments.value.map(document => document.run.execution_id)));
const costHistory = computed(() => runHistory(
  allDocuments.value.map(document => document.run).sort((left,right) => Number(left.totals.costs_usd.guesser)-Number(right.totals.costs_usd.guesser)),
  latestIds.value,
  run => ({x:run.totals.costs_usd.guesser,xDisplay:money(run.totals.costs_usd.guesser)}),
));
const fullCostHistory = computed(() => runHistory(
  allDocuments.value.map(document => document.run).sort((left,right) => Number(left.totals.costs_usd.total)-Number(right.totals.costs_usd.total)),
  latestIds.value,
  run => ({
    x:run.totals.costs_usd.total, xDisplay:money(run.totals.costs_usd.total),
    components:componentRows.map(component => ({label:component.label,value:componentValue(run,component.key),display:money(componentValue(run,component.key)),color:component.color})),
    detail:adjudicationRows.map(component => `${component.label} ${money(run.totals.costs_usd[component.key])}`).join(' · '),
  }),
));

// Rank and band come from the published cost order and stay fixed while sorting.
const runEntries = computed(() =>
  runs.value.map((run, index) => ({ run, rank: index + 1, band: costBand(index) })),
);
const amount = (value: string | null): number | null => (value === null ? null : Number(value));
const { sortedRows: sortedEntries, toggleSort, ariaSort } = useTableSort(runEntries, {
  model: (entry) => entry.run.model_name,
  guesser: (entry) => amount(entry.run.comparison.guesser_cost_per_episode_usd),
  full: (entry) => amount(entry.run.comparison.full_cost_per_episode_usd),
  support: (entry) => amount(entry.run.comparison.support_cost_per_episode_usd),
  share: (entry) => amount(entry.run.comparison.support_cost_share),
  total: (entry) => Number(entry.run.totals.costs_usd.total),
});

</script>

<template>
  <div class="page results-view">
    <ResultsContent
      :loading="loading"
      loading-label="Loading cost results"
      :error="error"
      @retry="reload"
      :empty="runs.length === 0"
    >
      <template #empty>
        <p class="eyebrow">Cost</p>
        <h2>No official runs are available.</h2>
      </template>

        <MetricGrid
          class="results-summary"
          :items="summaryMetrics"
          label="Cost summary"
          :max-columns="4"
        />

        <div class="result-chart-stack">
          <section
            class="panel result-chart-panel cost-panel"
            aria-labelledby="cost-chart-title"
          >
            <header class="panel-heading panel-heading--with-help">
              <div>
                <p class="eyebrow">Guesser cost</p>
                <h2 id="cost-chart-title">Guesser cost across the run.</h2>
              </div>
              <p>
                Each bar is the provider-reported cost of all Guesser calls in the run. It
                excludes answer-checking costs and earlier attempts of rounds rerun after a
                test system failure.
              </p>
              <ResultHelp label="Cost metric explanations">
                <InfoPopover label="Guesser and answer-checking cost">
                  <p>
                    Guesser cost covers calls to the tested model. Answer-checking cost covers
                    the Oracle, Reviewer, Judge, and Validator. Benchmark cost is the sum of
                    both.
                  </p>
                </InfoPopover>
                <InfoPopover label="Per round">
                  <p>
                    Cost per round is the run cost divided by the number of finished rounds.
                    This keeps runs with different numbers of rounds comparable.
                  </p>
                </InfoPopover>
                <InfoPopover label="Rerun rounds">
                  <p>
                    If a round failed because of the test system and was run again, only the
                    final attempt counts. The rerun cost of the earlier attempts is kept in
                    the records but left out of the comparison. It is shown below the run
                    total.
                  </p>
                </InfoPopover>
                <InfoPopover label="How this page is ordered">
                  <p>
                    The first chart is sorted by Guesser cost. The breakdown and table are
                    sorted by benchmark cost, so the order can differ.
                  </p>
                </InfoPopover>
              </ResultHelp>
            </header>
            <RunHistoryChart v-if="allRuns" :items="costHistory" mode="bar" x-label="Guesser cost ($)" value-format="currency" color="coral" />
            <MetricBars
              v-else
              :items="guesserCostBars"
              direction-label="Guesser cost · lower is better"
              color="coral"
              value-format="currency"
            />
          </section>

          <section
            class="panel result-chart-panel component-ledger"
            aria-labelledby="component-ledger-title"
          >
            <header class="panel-heading panel-heading--compact">
              <div>
                <p class="eyebrow">Total benchmark cost</p>
                <h3 id="component-ledger-title">Where the total cost came from.</h3>
              </div>
              <p>
                Bar length shows the total benchmark cost. Colors separate the Guesser, the
                Oracle, and the other answer checks (Reviewer, Judge, and Validator). Open the
                exact breakdown to compare those three.
              </p>
            </header>
            <RunHistoryChart v-if="allRuns" :items="fullCostHistory" mode="bar" x-label="Total benchmark cost ($)" value-format="currency" color="coral" />
            <StackedMetricBars
              v-else
              :rows="stackedRows"
              :segments="stackedSegments"
              direction-label="Total benchmark cost by component"
            />
          </section>
        </div>

        <RankingTable label="Cost comparison" min-width="960px">
            <thead>
              <tr>
                <th class="rank-column">
                  <span aria-hidden="true">#</span>
                  <span class="visually-hidden">Benchmark cost rank</span>
                </th>
                <th class="model-column" :aria-sort="ariaSort('model')">
                  <SortButton :labels="['Model']" :direction="ariaSort('model')" @sort="toggleSort('model')" />
                </th>
                <th data-numeric :aria-sort="ariaSort('guesser')">
                  <SortButton :labels="['Guesser cost', 'per round']" :direction="ariaSort('guesser')" @sort="toggleSort('guesser')" />
                </th>
                <th data-numeric :aria-sort="ariaSort('full')">
                  <SortButton :labels="['Benchmark cost', 'per round']" :direction="ariaSort('full')" @sort="toggleSort('full')" />
                </th>
                <th data-numeric :aria-sort="ariaSort('support')">
                  <SortButton :labels="['Answer-checking', 'cost per round']" :direction="ariaSort('support')" @sort="toggleSort('support')" />
                </th>
                <th data-numeric :aria-sort="ariaSort('share')">
                  <SortButton :labels="['Answer-checking', 'share']" :direction="ariaSort('share')" @sort="toggleSort('share')" />
                </th>
                <th data-numeric :aria-sort="ariaSort('total')">
                  <SortButton :labels="['Benchmark', 'run cost']" :direction="ariaSort('total')" @sort="toggleSort('total')" />
                </th>
              </tr>
            </thead>
            <tbody>
              <OfficialRunRankingRow
                v-for="{ run, rank, band } in sortedEntries"
                :key="run.execution_id"
                :rank="rank"
                :run="run"
                @click="openRun(run)"
              >
                <td data-numeric>
                  {{ moneyEpisode(run.comparison.guesser_cost_per_episode_usd) }}
                </td>
                <td data-numeric>
                  {{ moneyEpisode(run.comparison.full_cost_per_episode_usd) }}
                </td>
                <td data-numeric>
                  {{ moneyEpisode(run.comparison.support_cost_per_episode_usd) }}
                </td>
                <td data-numeric>{{ percent(run.comparison.support_cost_share) }}</td>
                <td data-numeric>
                  <div class="run-cost-value">
                    <span :class="`value-signal value-signal--${band}`">
                      {{ money(run.totals.costs_usd.total) }}
                    </span>
                    <small v-if="excludedRepairCost(run) > 0">
                      Rerun cost (excluded): {{ money(excludedRepairCost(run)) }}
                    </small>
                  </div>
                </td>
              </OfficialRunRankingRow>
            </tbody>
        </RankingTable>

        <div class="mobile-result-list" aria-label="Cost comparison">
          <MobileResultCard
            v-for="(run, index) in runs"
            :key="`mobile-${run.execution_id}`"
            :rank="index + 1"
            :name="run.model_name"
            :provider="providerFor(run.model_id)"
            :execution-id="run.execution_id"
            :date="run.completed_at"
            :to="modelSummaryRoute(run.model_id, run.execution_id)"
            :metrics="mobileCostMetrics(run)"
          />
        </div>

        <p class="results-note">
          Costs are as reported by the providers for the selected official runs. Earlier
          attempts of rounds rerun after a test system failure are excluded. A missing provider price can affect
          the comparison.
        </p>
    </ResultsContent>
  </div>
</template>

<style scoped>
.value-signal {
  display: inline-block;
  min-width: 4rem;
  padding: 0.28rem 0.5rem;
  border-left: var(--border-emphasis-width) solid;
  background: var(--surface-raised);
  text-align: right;
  white-space: nowrap;
}

.run-cost-value {
  display: inline-grid;
  justify-items: end;
  gap: 0.35rem;
}

.run-cost-value small {
  max-width: 12rem;
  color: var(--muted);
  font-size: var(--text-caption);
  font-weight: var(--font-weight-medium);
  line-height: 1.35;
  text-align: right;
  white-space: normal;
}

.value-signal--good {
  border-color: var(--state-clean);
}

.value-signal--middle {
  border-color: var(--state-warning);
}

.value-signal--bad {
  border-color: var(--coral);
}

</style>
