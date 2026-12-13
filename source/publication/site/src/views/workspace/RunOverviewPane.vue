<script setup lang="ts">
import { comparisonRoute, editionRoute, modelRoute } from "@/lib/route-location";
import { computed, onMounted, ref, watch } from "vue";
import type { RouteLocationRaw } from "vue-router";

import ContractStatusCard from "@/components/ContractStatusCard.vue";
import CostDonut, { type CostDonutItem } from "@/components/CostDonut.vue";
import MetricGrid, { type MetricGridItem } from "@/components/MetricGrid.vue";
import ModelName from "@/components/ModelName.vue";
import PublicationTime from "@/components/PublicationTime.vue";
import QuestionScore from "@/components/QuestionScore.vue";
import RankBadge from "@/components/RankBadge.vue";
import ReasoningEffort from "@/components/ReasoningEffort.vue";
import RunModelsSection from "@/components/run/RunModelsSection.vue";
import RunHistorySwitcher from "@/components/run/RunHistorySwitcher.vue";
import { getLeaderboard, getSubject, modelSlug, peekLeaderboard } from "@/lib/api";
import { readChartTheme } from "@/lib/chart-theme";
import {
  contractExampleRoute,
  firstBreachedTrial,
} from "@/lib/contract-example";
import {
  contractPercent,
  duration,
  integer,
  money,
  number,
  percent,
} from "@/lib/format";
import { runRoleCopy, runRoleOrder } from "@/lib/run-roles";
import { useRunWorkspace } from "@/lib/workspace-context";
import { rankPresentation } from "@/lib/rank-presentation";
import type { LeaderboardRow } from "@/lib/types";

const { document, run, subjects } = useRunWorkspace();
const leaderboard = ref<LeaderboardRow[]>(peekLeaderboard()?.leaderboard ?? []);
const exampleTo = ref<RouteLocationRaw | null>(null);
let exampleRequest = 0;

onMounted(async () => {
  if (leaderboard.value.length > 0) return;
  try {
    leaderboard.value = (await getLeaderboard()).leaderboard;
  } catch {
    leaderboard.value = [];
  }
});

const leaderboardRow = computed(() =>
  leaderboard.value.find((row) => row.execution_id === run.value?.execution_id),
);
const evaluatedCount = computed(
  () => leaderboard.value.filter((row) => row.status === "evaluated").length,
);
const summarySlug = computed(() => run.value ? modelSlug(run.value.model_id) : null);
const runDeck = computed(() => {
  const current = run.value;
  if (!current) return "";
  const outcome = current.model_failed === 0
    ? "All solved."
    : `${current.model_failed} failed.`;
  return `${current.terminal_trials} scored rounds across ${subjects.value.length} subjects, ` +
    `${current.iterations} rounds each. ${outcome}`;
});

watch(
  [run, subjects],
  ([currentRun, currentSubjects]) => {
    const request = ++exampleRequest;
    exampleTo.value = null;
    const breachedSubject = currentSubjects.find(
      (subject) => subject.contract.status === "breached",
    );
    if (currentRun === null || breachedSubject === undefined) return;
    void getSubject(currentRun.execution_id, breachedSubject.target_id)
      .then((document) => {
        if (request !== exampleRequest) return;
        const example = firstBreachedTrial(document.trials);
        if (example === null) return;
        exampleTo.value = contractExampleRoute(
          currentRun.execution_id,
          breachedSubject.target_id,
          example.trial_id,
        );
      })
      .catch(() => {
        if (request === exampleRequest) exampleTo.value = null;
      });
  },
  { immediate: true },
);

const costLedger = computed<CostDonutItem[]>(() => {
  const current = run.value;
  if (current === null) return [];
  const colors = readChartTheme().roles;
  return [
    {
      label: runRoleCopy.guesser.costLabel,
      value: Number(current.totals.costs_usd.guesser),
      display: money(current.totals.costs_usd.guesser),
      color: colors.guesser,
      primary: true,
    },
    {
      label: runRoleCopy.oracle.costLabel,
      value: Number(current.totals.costs_usd.primary_oracle),
      display: money(current.totals.costs_usd.primary_oracle),
      color: colors.oracle,
    },
    {
      label: runRoleCopy.reviewer.costLabel,
      value: Number(current.totals.costs_usd.reviewer),
      display: money(current.totals.costs_usd.reviewer),
      color: colors.reviewer,
    },
    {
      label: runRoleCopy.judge.costLabel,
      value: Number(current.totals.costs_usd.judge),
      display: money(current.totals.costs_usd.judge),
      color: colors.judge,
    },
    {
      label: runRoleCopy.validator.costLabel,
      value: Number(current.totals.costs_usd.validator),
      display: money(current.totals.costs_usd.validator),
      color: colors.validator,
    },
  ];
});

const excludedRepair = computed(() => run.value?.totals.excluded_repair ?? null);
const hasExcludedRepairCost = computed(
  () => Number(excludedRepair.value?.cost_usd ?? 0) > 0,
);

const summaryMetrics = computed<MetricGridItem[]>(() => {
  const current = run.value;
  if (current === null) return [];
  return [
    {
      key: "success",
      label: "Solved",
      value: percent(current.success_rate),
    },
    {
      key: "contract",
      label: "Valid format",
      value: contractPercent(
        current.contract.compliance_rate,
        current.contract.violations,
      ),
      tone: current.contract.status === "breached" ? "danger" : "default",
      linkLabel: exampleTo.value === null ? undefined : "View one example",
      to: exampleTo.value ?? undefined,
    },
    {
      key: "cost",
      label: "Guesser cost",
      value: money(current.totals.costs_usd.guesser),
      tone: "accent",
    },
    {
      key: "time",
      label: "Guesser time",
      value: duration(current.totals.guesser_think_time_ms),
    },
  ];
});

const roleGuide = runRoleOrder.map((role) => ({
  role,
  ...runRoleCopy[role],
}));
</script>

<template>
  <article v-if="run" class="run-overview-pane pane-scroll">
    <header class="run-workspace-hero workspace-detail-boundary">
      <div>
        <p class="eyebrow">Official run · <PublicationTime :value="run.completed_at" date-only /></p>
        <h1><ModelName :name="run.model_name" /></h1>
        <p class="run-deck">{{ runDeck }}</p>
        <p v-if="leaderboardRow" class="run-search-facts">
          <span v-if="leaderboardRow.rank !== null">
            <span aria-hidden="true">Rank </span><RankBadge :rank="leaderboardRow.rank" v-bind="rankPresentation(leaderboardRow, leaderboard)" /> of {{ evaluatedCount }}
          </span>
          <span>{{ leaderboardRow.model.provider }}</span>
          <ReasoningEffort :effort="leaderboardRow.model.reasoning_effort" compact />
        </p>
        <nav v-if="document" class="run-links" aria-label="Explore this run">
          <RouterLink v-if="summarySlug" class="mobile-summary" :to="modelRoute(summarySlug, document.edition_id)">Model summary</RouterLink>
          <RouterLink :to="comparisonRoute([run.execution_id], document.edition_id)">Compare this run</RouterLink>
          <a href="#run-details">Cost and timing ↓</a>
        </nav>
        <RunHistorySwitcher v-if="document" class="mobile-run-history" :run="run" :edition-id="document.edition_id" />
      </div>
      <QuestionScore
        class="run-primary-score"
        :score="run.question_score"
        :max-questions="run.max_questions"
        label="Question score"
        variant="wide"
        explain
        :confidence-interval="run.question_score_confidence_interval"
      />
    </header>

    <section class="mobile-subjects" aria-labelledby="mobile-subjects-title">
      <header>
        <h2 id="mobile-subjects-title">Subjects</h2>
        <span>Choose one to read its rounds</span>
      </header>
      <RouterLink
        v-for="(subject, index) in subjects"
        :key="subject.target_id"
        :to="{
          name: 'subject',
          params: {
            executionId: run.execution_id,
            targetId: subject.target_id,
          },
        }"
      >
        <span>{{ String(index + 1).padStart(2, "0") }}</span>
        <strong>{{ subject.display_name }}</strong>
        <small>{{ number(subject.average_questions) }} avg</small>
        <span aria-hidden="true">→</span>
      </RouterLink>
    </section>

    <MetricGrid
      id="run-details" tabindex="-1"
      class="workspace-metrics workspace-detail-boundary"
      :items="summaryMetrics"
      label="Run summary"
      :max-columns="4"
    />

    <div class="run-overview-grid workspace-detail-boundary">
      <div class="run-overview-stack">
        <section class="workspace-card run-totals" aria-labelledby="run-totals-title">
          <header class="workspace-card-heading">
            <div>
              <p class="eyebrow">Complete benchmark</p>
              <h2 id="run-totals-title">Run totals.</h2>
            </div>
            <p>Includes the Guesser and all answer-checking models.</p>
          </header>
          <dl>
            <div>
              <dt>Total tokens</dt>
              <dd>{{ integer(run.totals.total_tokens) }}</dd>
            </div>
            <div>
              <dt>Total runtime</dt>
              <dd>{{ duration(run.totals.runtime_ms) }}</dd>
            </div>
            <div>
              <dt>Guesser calls</dt>
              <dd>{{ integer(run.totals.guesser_calls) }}</dd>
            </div>
            <div>
              <dt>Completed</dt>
              <dd><PublicationTime :value="run.completed_at" /></dd>
            </div>
          </dl>
        </section>

        <ContractStatusCard
          :contract="run.contract"
          affected-unit="rounds"
          :example-to="exampleTo"
        />

        <section class="workspace-card provenance-card">
          <p class="eyebrow">Run details</p>
          <dl>
            <div><dt>Execution</dt><dd><code>{{ run.execution_id }}</code></dd></div>
            <div><dt>Model ID</dt><dd><code>{{ run.model_id }}</code></dd></div>
            <div><dt>Benchmark</dt><dd><code>{{ run.benchmark_id }}</code></dd></div>
            <div><dt>Base seed</dt><dd><code>{{ run.base_seed }}</code></dd></div>
            <div><dt>Git commit</dt><dd><code>{{ run.git_commit.slice(0, 12) }}</code></dd></div>
          </dl>
        </section>
      </div>

      <section class="workspace-card role-ledger" aria-labelledby="role-ledger-title">
        <header class="workspace-card-heading">
          <div>
            <p class="eyebrow">Recorded cost</p>
            <h2 id="role-ledger-title">By role.</h2>
          </div>
        </header>
        <CostDonut
          :items="costLedger"
          :total-display="money(run.totals.costs_usd.total)"
        />
        <div v-if="hasExcludedRepairCost && excludedRepair" class="excluded-repair-cost">
          <span>Rerun cost (excluded)</span>
          <strong>{{ money(excludedRepair.cost_usd) }}</strong>
          <small>
            {{ integer(excludedRepair.superseded_attempts) }} earlier
            attempt{{ excludedRepair.superseded_attempts === 1 ? "" : "s" }} in
            {{ integer(excludedRepair.affected_trials) }} rerun
            round{{ excludedRepair.affected_trials === 1 ? "" : "s" }}. Not included above.
          </small>
        </div>
        <div class="role-guide">
          <p>Roles in this cost:</p>
          <dl>
            <div v-for="role in roleGuide" :key="role.role">
              <dt>{{ role.costLabel }}</dt>
              <dd>{{ role.description }}</dd>
            </div>
          </dl>
          <RouterLink :to="editionRoute('methodology', { hash: '#answer-checks' })">
            How the roles and answer checks work →
          </RouterLink>
        </div>
      </section>
    </div>

    <RunModelsSection
      v-if="run.models.length > 0"
      class="workspace-detail-boundary"
      :models="run.models"
    />

  </article>
</template>

<style scoped>
.pane-scroll {
  height: 100%;
  overflow-y: auto;
  overscroll-behavior-y: contain;
  scrollbar-gutter: stable;
}

.run-overview-pane {
  --run-overview-column: minmax(0, 1fr);

  padding: var(--workspace-gutter);
}

.run-workspace-hero {
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(19rem, 0.65fr);
  column-gap: clamp(2rem, 5vw, 5rem);
  row-gap: 1.5rem;
  align-items: center;
  padding: clamp(0.5rem, 1vw, 1rem) 0 clamp(1.5rem, 3vw, 2.5rem);
}

.run-workspace-hero > div:first-child {
  margin-top: 0;
}

.run-workspace-hero h1 {
  max-width: 14ch;
  margin: 0;
  font-family: var(--font-display);
  font-size: var(--text-workspace-title);
  font-weight: var(--font-weight-medium);
  letter-spacing: -0.058em;
  line-height: var(--text-workspace-title--line-height);
}

.run-workspace-hero h1 :deep(.model-name) {
  row-gap: 0.35rem;
}

.run-deck {
  max-width: 46rem;
  margin: 1.2rem 0 0;
  color: var(--muted);
  font-size: 1rem;
  line-height: 1.65;
}

.run-search-facts {
  display: flex;
  flex-wrap: wrap;
  gap: 0.55rem 1rem;
  align-items: center;
  margin: 0.9rem 0 0;
  color: var(--muted);
  font-size: var(--text-small);
}

.run-search-facts > span:not(.reasoning-effort) {
  font-weight: var(--font-weight-semibold);
}

.run-primary-score {
  padding: clamp(0.95rem, 1.25vw, 1.15rem);
  border-top: var(--border-emphasis-width) solid var(--blue);
  background: var(--paper-bright);
}

.workspace-metrics {
  grid-template-columns: repeat(4, var(--run-overview-column));
  margin-bottom: 0;
}

.run-totals dt,
.provenance-card dt {
  color: var(--muted);
  font-size: var(--text-caption);
  font-weight: var(--font-weight-bold);
  letter-spacing: 0.09em;
  text-transform: uppercase;
}

.run-overview-grid {
  display: grid;
  grid-template-columns: repeat(2, var(--run-overview-column));
  align-items: stretch;
  margin-top: -1px;
  background: transparent;
  gap: 0;
}

.run-overview-stack {
  display: grid;
  min-width: 0;
  grid-template-rows: auto auto minmax(0, 1fr);
}

.run-overview-stack > * + * {
  margin-top: -1px;
}

.role-ledger {
  margin-left: -1px;
}

.workspace-card {
  min-width: 0;
  padding: var(--workspace-panel-padding);
  border: var(--rule-default);
  background: var(--paper-bright);
}

.workspace-card-heading {
  display: flex;
  justify-content: space-between;
  gap: 1.5rem;
  align-items: end;
  margin-bottom: 1.4rem;
}

.workspace-card-heading h2 {
  margin: 0;
  font-family: var(--font-display);
  font-size: var(--text-card-title);
  font-weight: var(--font-weight-medium);
  letter-spacing: -0.045em;
  line-height: 1;
}

.workspace-card-heading > p {
  max-width: 18rem;
  margin: 0;
  color: var(--muted);
  font-size: 0.75rem;
  line-height: 1.5;
}

.run-totals dl {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  margin: 0;
  border: var(--rule-subtle);
}

.run-totals dl > div {
  min-width: 0;
  padding: 1rem;
  border-right: var(--rule-subtle);
  border-bottom: var(--rule-subtle);
}

.run-totals dl > div:nth-child(even) {
  border-right: 0;
}

.run-totals dl > div:nth-last-child(-n + 2) {
  border-bottom: 0;
}

.run-totals dd {
  margin: 0.4rem 0 0;
  font-size: 0.9rem;
  font-weight: var(--font-weight-bold);
}

.provenance-card dl {
  display: grid;
  gap: 0.7rem;
  margin: 0;
}

.provenance-card dl > div {
  display: grid;
  grid-template-columns: 5rem minmax(0, 1fr);
  gap: 0.8rem;
}

.provenance-card dd {
  min-width: 0;
  margin: 0;
  overflow-wrap: anywhere;
  font-size: 0.72rem;
}

.role-guide {
  margin-top: 1.2rem;
  padding-top: 1rem;
  border-top: var(--rule-subtle);
}

.excluded-repair-cost {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 0.2rem 1rem;
  margin-top: 1.2rem;
  padding: 0.8rem 0;
  border-top: var(--rule-subtle);
  border-bottom: var(--rule-subtle);
  color: var(--muted);
  font-size: var(--text-caption);
}

.excluded-repair-cost span,
.excluded-repair-cost strong {
  color: var(--ink);
  font-weight: var(--font-weight-bold);
}

.excluded-repair-cost small {
  grid-column: 1 / -1;
  font-size: inherit;
  line-height: 1.45;
}

.role-guide > p {
  margin: 0 0 0.75rem;
  font-size: var(--text-caption);
  font-weight: var(--font-weight-bold);
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.role-guide dl {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.65rem 1rem;
  margin: 0 0 1rem;
}

.role-guide dl > div {
  min-width: 0;
}

.role-guide dt {
  font-size: var(--text-caption);
  font-weight: var(--font-weight-bold);
}

.role-guide dd {
  margin: 0.18rem 0 0;
  color: var(--muted);
  font-size: var(--text-caption);
  line-height: 1.45;
}

.role-guide a {
  font-size: var(--text-caption);
  font-weight: var(--font-weight-semibold);
}

.run-links {
  display: flex;
  flex-wrap: wrap;
  gap: 0 1rem;
  align-items: center;
  font-weight: var(--font-weight-semibold);
  font-size: var(--text-small);
  color: var(--blue-ink);
}

.run-links a { display: inline-flex; align-items: center; min-height: 44px; }
.run-links .mobile-summary, .run-links a[href="#run-details"] { display: none; }
.mobile-run-history,
.mobile-subjects {
  display: none;
}

@media (max-width: 1050px) {
  .run-workspace-hero,
  .run-overview-grid {
    grid-template-columns: 1fr;
  }

  .role-ledger {
    margin-top: -1px;
    margin-left: 0;
  }
}

@media (max-width: 760px) {
  .pane-scroll {
    height: auto;
    overflow: visible;
    scrollbar-gutter: auto;
  }

  .run-overview-pane {
    padding: 1.2rem 1rem 2rem;
    scrollbar-gutter: auto;
  }

  .run-workspace-hero {
    gap: 0.8rem;
    padding: 0.35rem 0 0.8rem;
  }

  .run-workspace-hero h1 {
    max-width: 12ch;
    font-size: clamp(2.6rem, 11vw, 3.6rem);
    line-height: 0.94;
  }

  .run-deck {
    margin-top: 0.9rem;
    font-size: 0.9rem;
    line-height: 1.55;
  }

  .run-primary-score {
    padding: 0.75rem 1rem;
  }

  .run-search-facts { margin-top: 0.5rem; }
  .run-links { justify-content: space-between; gap: 0 0.6rem; font-size: var(--text-caption); }
  .run-links .mobile-summary, .run-links a[href="#run-details"] { display: inline-flex; }
  .workspace-metrics {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .run-totals dl {
    grid-template-columns: 1fr;
  }

  .role-guide dl {
    grid-template-columns: 1fr;
  }

  .run-totals dl > div {
    border-right: 0;
  }

  .run-totals dl > div:nth-last-child(2) {
    border-bottom: var(--rule-subtle);
  }

  .mobile-subjects {
    display: grid;
    margin: 1px 0;
    border: var(--rule-default);
    background: var(--paper-bright);
  }

  .mobile-run-history {
    display: block;
    margin-block: 0;
  }

  .mobile-subjects header {
    display: flex;
    flex-wrap: wrap;
    gap: 0.35rem;
    justify-content: space-between;
    align-items: center;
    padding: 1rem;
    color: var(--text-secondary);
    font-size: var(--text-caption);
    border-bottom: var(--rule-default);
  }

  .mobile-subjects h2 {
    margin: 0;
    color: var(--ink);
    font-family: var(--font-display);
    font-size: 1.65rem;
    font-weight: var(--font-weight-medium);
  }

  .mobile-subjects a {
    display: grid;
    grid-template-columns: 1.7rem minmax(0, 1fr) auto auto;
    gap: 0.7rem;
    align-items: center;
    min-height: 52px;
    padding: 0.6rem 1rem;
    border-bottom: var(--rule-subtle);
    text-decoration: none;
  }

  .mobile-subjects a:last-child {
    border-bottom: 0;
  }

  .mobile-subjects a:hover {
    background: var(--surface-accent-soft);
  }

  .mobile-subjects a:active {
    background: var(--surface-rail);
  }

  .mobile-subjects a:focus-visible {
    z-index: 1;
    outline: var(--focus-ring);
    outline-offset: -3px;
  }

  .mobile-subjects a > span:first-child,
  .mobile-subjects small {
    color: var(--muted);
    font-size: var(--text-caption);
  }

  .mobile-subjects strong {
    overflow: hidden;
    font-size: 0.78rem;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .mobile-subjects a > span:last-child {
    color: var(--blue-ink);
    font-size: 0.9rem;
    font-weight: var(--font-weight-bold);
  }
}
</style>
