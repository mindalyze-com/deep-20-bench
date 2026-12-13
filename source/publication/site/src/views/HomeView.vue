<script setup lang="ts">
import { editionRoute } from "@/lib/route-location";
import { computed, ref } from "vue";
import { useRouter } from "vue-router";

import ComparisonRankingTable from "@/components/ComparisonRankingTable.vue";
import EmptyEditionResults from "@/components/EmptyEditionResults.vue";
import { useEditionContext } from "@/lib/use-edition-context";
import ErrorState from "@/components/ErrorState.vue";
import IllustrativeRoundExample from "@/components/IllustrativeRoundExample.vue";
import LoadingState from "@/components/LoadingState.vue";
import MobileResultCard from "@/components/MobileResultCard.vue";
import ModelRunLink from "@/components/ModelRunLink.vue";
import QuestionScore from "@/components/QuestionScore.vue";
import RankBadge from "@/components/RankBadge.vue";
import ReasoningEffort from "@/components/ReasoningEffort.vue";
import ScoreDotPlot from "@/components/ScoreDotPlot.vue";
import {
  getLeaderboard,
  getManifest,
  peekLeaderboard,
  peekManifest,
} from "@/lib/api";
import {
  confidenceIntervalLabel,
  contractPercent,
  countWord,
  formatCount,
  money,
  number,
  percent,
} from "@/lib/format";
import { setRouteContext, useActiveRouteContext } from "@/lib/route-context";
import { modelSummaryRoute, runRoute } from "@/lib/route-location";
import {
  leaderboardScoreDot,
  questionScoreChartSummary,
  questionScoreRankingRule,
  type ScoreDot,
} from "@/lib/result-chart";
import { confidenceIntervalWidth } from "@/lib/confidence-width";
import { hasScoreTies, rankPresentation } from "@/lib/rank-presentation";
import { supportResource } from "@/lib/site-resources";
import { useRepeatAverages } from "@/lib/use-repeat-averages";
import { leaderboardSortAccessors, useTableSort } from "@/lib/use-table-sort";
import type {
  LeaderboardDocument,
  LeaderboardRow,
  ManifestDocument,
} from "@/lib/types";

const manifest = ref<ManifestDocument | null>(peekManifest());
const leaderboard = ref<LeaderboardDocument | null>(peekLeaderboard());
const error = ref<string | null>(null);
const router = useRouter();
const { qualified } = useEditionContext();
const {
  averages: repeatAverages,
  loading: repeatAveragesLoading,
  error: repeatAveragesError,
  load: loadRepeatAverages,
} = useRepeatAverages();

const applyRouteContext = (): void => {
  setRouteContext({
    title: "Deep20Bench",
    description:
      "Compare AI models playing Twenty Questions: how they choose questions, use earlier answers, follow the rules, and compare on score, cost, and time.",
    level: null,
    position: null,
    crumbs: [],
    previous: null,
    next: null,
  });
};

const applyRouteContextIfActive = useActiveRouteContext(applyRouteContext);

const load = async (): Promise<void> => {
  try {
    [manifest.value, leaderboard.value] = await Promise.all([
      getManifest(),
      getLeaderboard(),
    ]);
    applyRouteContextIfActive();
  } catch (reason: unknown) {
    error.value = reason instanceof Error ? reason.message : "Publication data is unavailable.";
  }
};

if (manifest.value === null || leaderboard.value === null) void load();

const evaluated = computed(() =>
  (leaderboard.value?.leaderboard ?? []).filter((row) => row.status === "evaluated"),
);
// The home table's cost column is the whole benchmark run cost.
const homeSortAccessors = {
  ...leaderboardSortAccessors,
  cost: (row: LeaderboardRow) =>
    row.total_cost_usd === null ? null : Number(row.total_cost_usd),
};
const { sortedRows, toggleSort, ariaSort } = useTableSort(evaluated, homeSortAccessors);
const failurePenalty = computed(() => {
  const value = manifest.value;
  return value === null
    ? 51
    : value.active_cohort.max_questions + value.score_policy.failure_penalty_offset;
});
const winnerRows = computed<Array<LeaderboardRow & { execution_id: string }>>(() => {
  const winner = manifest.value?.winner;
  if (winner === null || winner === undefined) return [];
  return winner.model_ids.flatMap((modelId) => {
    const row = evaluated.value.find((candidate) => candidate.model.model_id === modelId);
    return row === undefined || row.execution_id === null
      ? []
      : [{ ...row, execution_id: row.execution_id }];
  });
});
const scorePeers = computed<Array<LeaderboardRow & { execution_id: string }>>(() =>
  evaluated.value.flatMap((row) =>
    row.question_score === manifest.value?.winner?.question_score && row.rank !== 1 && row.execution_id !== null
      ? [{ ...row, execution_id: row.execution_id }]
      : []),
);
const allLeadersSucceeded = computed(() =>
  winnerRows.value.length > 0 && winnerRows.value.every((row) =>
    row.terminal_trials > 0 && row.successful === row.terminal_trials),
);
const numberWords: Record<number, string> = { 3: "three", 4: "four", 5: "five" };
const leaderSummary = computed(() => {
  const first = winnerRows.value[0];
  const cohort = manifest.value?.active_cohort;
  if (first === undefined || cohort === undefined) return "";
  if (allLeadersSucceeded.value && first.question_score !== null) {
    // Released editions have equal rounds per subject. For fully successful runs,
    // score times rounds recovers the counted total, without failure penalties.
    const questions = Math.round(Number(first.question_score) * first.terminal_trials);
    const count = winnerRows.value.length;
    const models = count === 1 ? "This model" : count === 2 ? "Both models" : `All ${numberWords[count] ?? count} models`;
    return `${models} used ${questions} questions${count === 1 ? '' : ' each'} over ` +
      `${first.terminal_trials} rounds (${cohort.target_ids.length} subjects × ` +
      `${cohort.iterations}) and solved every round.`;
  }
  if (winnerRows.value.length === 1) {
    const missed = first.terminal_trials - first.successful;
    return `Average over ${first.terminal_trials} rounds (${cohort.target_ids.length} subjects × ` +
      `${cohort.iterations}), including ${missed} failed ${missed === 1 ? "round" : "rounds"} ` +
      `scored at ${failurePenalty.value}.`;
  }
  return `These models have the same average score over ${first.terminal_trials} rounds each.`;
});
const intervalWidthLabel = (row: LeaderboardRow): string => {
  const interval = row.question_score_confidence_interval;
  return interval === null ? "Unavailable" : number(
    confidenceIntervalWidth(Number(interval.lower), Number(interval.upper)), 2,
  );
};
const openRun = (row: LeaderboardRow): void => {
  if (row.execution_id !== null) void router.push(runRoute(row.execution_id));
};
const scoreDots = computed<ScoreDot[]>(() =>
  evaluated.value.map((row) => leaderboardScoreDot(row)),
);
</script>

<template>
  <div id="route-content" class="page home-page" tabindex="-1">
    <LoadingState v-if="manifest === null && error === null" label="Loading overview" />
    <ErrorState v-else-if="error !== null" :message="error" />
    <template v-else-if="manifest !== null && leaderboard !== null">
      <section class="home-hero site-boundary-shell">
        <div class="hero-grid" aria-hidden="true"></div>
        <div class="home-hero-inner site-boundary">
          <div class="hero-copy">
            <p class="eyebrow">Deep20Bench {{ manifest.active_cohort.edition_label }} · {{ manifest.active_cohort.edition_status === 'current' ? 'Current edition' : 'Previous edition' }}</p>
            <h1>How well can AI models play Twenty Questions?</h1>
            <p class="hero-lead">
              Deep20Bench is a public AI benchmark for large language models (LLMs). It measures how
              many questions a model needs to identify a hidden subject: a person, character, or
              thing.
              <template v-if="qualified">Most questions get a clear <strong>Yes</strong> or
                <strong>No</strong>. When the facts are less clear, the answer can be Rather yes,
                Rather no, or Unknown.</template>
              <template v-else>Most questions get a clear <strong>Yes</strong> or
                <strong>No</strong>. When the facts are unclear, the answer is Unknown.</template>
            </p>
            <div class="hero-actions">
              <RouterLink class="button button-primary" :to="editionRoute('results')">
                Explore results →
              </RouterLink>
              <RouterLink
                v-if="winnerRows[0]"
                class="button button-secondary"
                :to="runRoute(winnerRows[0].execution_id)"
                :aria-label="`Explore a run by ${winnerRows[0].model.display_name}`"
              >
                Explore a run →
              </RouterLink>
            </div>
          </div>
          <IllustrativeRoundExample />
          <div class="hero-details">
            <article>
              <p class="hero-detail-label">How scoring works</p>
              <p>
                The model only knows a broad category, such as “video game character”. It gets
                up to {{ manifest.active_cohort.max_questions }} questions,
                more than the traditional twenty, so more rounds can finish. Each question, wrong
                guess, or reply in the wrong format adds one to the score. If the model never
                finds the subject, the round scores {{ failurePenalty }}. The final score is the
                average over all rounds; lower is better.
              </p>
            </article>
            <article class="hero-pilot-note">
              <p class="hero-detail-label">This edition</p>
              <p v-if="evaluated.length > 0">
                This edition compares {{ evaluated.length }} models on
                {{ countWord(manifest.active_cohort.target_ids.length) }} subjects, with
                {{ countWord(manifest.active_cohort.iterations) }} rounds per subject. All
                results and transcripts are public. Each edition has its own comparison settings and results.
              </p>
              <p v-else>
                Edition {{ manifest.active_cohort.edition_label }} has
                {{ manifest.active_cohort.target_ids.length }} subjects, with
                {{ manifest.active_cohort.iterations }} rounds per subject. No model has a
                complete result yet. Edition 1.0 results are still available.
              </p>
              <div class="hero-discussions">
                <p>Suggest what we should test next on GitHub Discussions.</p>
                <div class="hero-discussion-links">
                  <a
                    href="https://github.com/mindalyze-com/deep-20-bench/discussions"
                    target="_blank"
                    rel="noreferrer"
                  >
                    Join discussion <span aria-hidden="true">↗</span>
                    <span class="visually-hidden">(opens in a new tab)</span>
                  </a>
                  <a :href="supportResource.href" target="_blank" rel="noreferrer">
                    Support future benchmark runs <span aria-hidden="true">↗</span>
                    <span class="visually-hidden">(opens in a new tab)</span>
                  </a>
                </div>
              </div>
            </article>
          </div>
        </div>
      </section>

      <div v-if="evaluated.length === 0" class="site-boundary-shell home-edition-empty"><div class="site-boundary"><EmptyEditionResults /></div></div>

      <section id="how-it-works" class="content-section">
        <div class="content-inner">
          <header class="section-heading">
            <div>
              <p class="eyebrow">What the game tests</p>
              <h2>The game combines several abilities.</h2>
            </div>
            <p>
              Each answer should improve the model’s next question.
              <RouterLink class="text-link" :to="editionRoute('why')">Why this game works →</RouterLink>
            </p>
          </header>
          <div class="ability-grid">
            <article>
              <span>01</span>
              <h3>World knowledge</h3>
              <p>Know which facts help narrow down the subject.</p>
            </article>
            <article>
              <span>02</span>
              <h3>Question strategy</h3>
              <p>Choose questions that remove many possibilities.</p>
            </article>
            <article>
              <span>03</span>
              <h3>Using earlier answers</h3>
              <p>Use all earlier questions and answers to plan the next question.</p>
            </article>
            <article>
              <span>04</span>
              <h3>Knowing when to guess</h3>
              <p>Guess at the right moment, before the limit.</p>
            </article>
          </div>
          <div class="adjudication">
            <div>
              <p class="eyebrow">How the game is played</p>
              <h3>The Guesser asks. Other models answer and check.</h3>
            </div>
            <div class="adjudication-summary">
              <p v-if="qualified">
                The Guesser is the model being tested: it asks questions and makes the final guess.
                The Oracle answers using web research and, if the run's rules allow, its own
                knowledge. A Reviewer checks every answer except Unknown without seeing the
                Oracle's answer. If they disagree, a Judge decides without seeing either answer.
                The Guesser receives only the final answer.
              </p>
              <p v-else>
                The Guesser is the model being tested: it asks yes-or-no questions and makes the final
                guess. For every question, the Oracle searches the web and cites evidence instead
                of relying on memory. A Reviewer checks every YES or NO against that evidence
                without seeing the Oracle's answer. If they disagree, a Judge decides without
                seeing either answer. The Guesser receives only the final YES, NO, or UNKNOWN.
              </p>
              <RouterLink
                class="text-link"
                :to="editionRoute('methodology', { hash: '#answer-checks' })"
              >
                How the game and answer checks work →
              </RouterLink>
            </div>
          </div>
        </div>
      </section>

      <section v-if="evaluated.length > 0" class="content-section leaderboard-section">
        <div class="content-inner">
          <header class="section-heading">
            <div>
              <p class="eyebrow">Edition {{ manifest.active_cohort.edition_label }} results</p>
              <h2>{{ evaluated.length === 1 ? 'One tested model.' : 'The Twenty Questions LLM leaderboard.' }}</h2>
            </div>
            <p>
              Lower is better. A failed round scores {{ failurePenalty }}.
            </p>
          </header>

          <template v-if="evaluated.length > 0">
            <article v-if="manifest.winner && evaluated.length > 1" class="winner-card">
              <div>
                <template v-if="manifest.winner.joint">
                <h3>Tied for first place</h3>
                <ul class="winner-list" aria-label="Models tied for first place">
                  <li v-for="row in winnerRows" :key="row.model.model_id">
                    <RankBadge :rank="row.rank" v-bind="rankPresentation(row, evaluated)" dark />
                    <RouterLink class="winner-link" :to="modelSummaryRoute(row.model.model_id, row.execution_id)">
                      {{ row.model.display_name }} →
                    </RouterLink>
                    <span v-if="row.question_score_confidence_interval !== null" class="winner-meta">
                      95% CI width: {{ intervalWidthLabel(row) }} questions
                    </span>
                    <span v-else class="winner-meta">95% CI unavailable</span>
                    <span v-if="!allLeadersSucceeded" class="winner-meta">
                      Failed {{ row.terminal_trials - row.successful }} of {{ row.terminal_trials }} rounds
                    </span>
                  </li>
                </ul>
                </template>
                <template v-else>
                <p class="eyebrow">First place</p>
                <h3 class="winner-identity"><RankBadge :rank="1" :note="winnerRows[0] ? rankPresentation(winnerRows[0], evaluated).note : undefined" dark /> <span>{{ manifest.winner.display_names[0] }}</span></h3>
                <div v-for="row in winnerRows" :key="row.model.model_id" class="winner-meta-row">
                  <ReasoningEffort :effort="row.model.reasoning_effort" dark />
                  <RouterLink class="winner-link" :to="modelSummaryRoute(row.model.model_id, row.execution_id)">
                    View model results →
                  </RouterLink>
                </div>
                </template>
                <p class="winner-note">{{ leaderSummary }}</p>
                <p v-if="scorePeers.length > 0" class="winner-note winner-comparison">
                  Same average score as
                  <template v-for="(row, index) in scorePeers" :key="row.model.model_id">
                    {{ index > 0 ? ', ' : '' }}
                    <RouterLink :to="modelSummaryRoute(row.model.model_id, row.execution_id)">{{ row.model.display_name }}</RouterLink>
                    <RankBadge :rank="row.rank" v-bind="rankPresentation(row, evaluated)" dark /></template><template v-if="scorePeers.length === 1 && winnerRows[0]?.question_score_confidence_interval && scorePeers[0]?.question_score_confidence_interval">;
                    ranked higher by narrower 95% CI
                    ({{ intervalWidthLabel(winnerRows[0]!) }} vs {{ intervalWidthLabel(scorePeers[0]!) }}).
                  </template>
                  <template v-else>; CI width decides the rank.</template>
                </p>
              </div>
              <QuestionScore
                :score="manifest.winner.question_score"
                :max-questions="manifest.active_cohort.max_questions"
                :label="manifest.winner.joint ? 'Shared average score' : 'Question score'"
                variant="hero"
                theme="dark"
                explain
                :confidence-interval="winnerRows[0]?.question_score_confidence_interval ?? null"
              />
            </article>

            <p v-if="hasScoreTies(evaluated)" class="results-note score-ranking-note">{{ questionScoreRankingRule }}</p>

            <div class="leaderboard-layout">
              <div class="score-chart">
                <h3 class="chart-title">Question score</h3>
                <p class="chart-description">{{ questionScoreChartSummary }}</p>
                <ScoreDotPlot
                  :items="scoreDots"
                  :repeat-averages="repeatAverages"
                  :repeat-averages-loading="repeatAveragesLoading"
                  :repeat-averages-error="repeatAveragesError"
                  @request-repeat-averages="loadRepeatAverages"
                />
              </div>
            </div>

            <ComparisonRankingTable
              variant="home"
              label="Leaderboard table"
              :sort-direction="ariaSort"
              @sort="toggleSort"
            >
                <tbody>
                  <tr
                    v-for="row in sortedRows"
                    :key="row.model.model_id"
                    :class="{
                      'result-row--clickable': row.execution_id !== null,
                      'result-row--navigable': row.execution_id !== null,
                    }"
                    @click="openRun(row)"
                  >
                    <td class="rank-column"><RankBadge :rank="row.rank" v-bind="rankPresentation(row, evaluated)" /></td>
                    <td class="model-column">
                      <ModelRunLink
                        v-if="row.execution_id"
                        :to="modelSummaryRoute(row.model.model_id, row.execution_id)"
                        :name="row.model.display_name"
                        :meta="`${row.model.model_id} · ${row.model.provider}`"
                        :execution-id="row.execution_id"
                        :date="row.completed_at"
                      />
                      <strong v-else>{{ row.model.display_name }}</strong>
                      <small v-if="row.execution_id === null">
                        {{ row.model.model_id }} · {{ row.model.provider }}
                      </small>
                    </td>
                    <td class="primary-metric-column" data-numeric>
                      <QuestionScore
                        :score="row.question_score"
                        :confidence-interval="row.question_score_confidence_interval"
                        variant="table"
                      />
                    </td>
                    <td class="reasoning-column">
                      <ReasoningEffort :effort="row.model.reasoning_effort" compact />
                    </td>
                    <td class="success-column" data-numeric>{{ percent(row.success_rate) }}</td>
                    <td class="contract-column" data-numeric>
                      {{
                        contractPercent(
                          row.contract?.compliance_rate,
                          row.contract?.violations ?? 0,
                        )
                      }}
                      <small v-if="row.contract?.status === 'breached'">
                        {{ formatCount(row.contract.violations, "violation") }}
                      </small>
                    </td>
                    <td class="cost-column" data-numeric>{{ money(row.total_cost_usd) }}</td>
                  </tr>
                </tbody>
            </ComparisonRankingTable>

            <div class="mobile-result-list" aria-label="Leaderboard">
              <MobileResultCard
                v-for="row in evaluated"
                :key="`mobile-${row.model.model_id}`"
                :rank="row.rank ?? '-'"
                :rank-tied="rankPresentation(row, evaluated).tied"
                :rank-note="rankPresentation(row, evaluated).note"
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
                  { label: 'Benchmark run cost', value: money(row.total_cost_usd) },
                ]"
              />
            </div>
          </template>


        </div>
      </section>

      <section class="content-section trust-section">
        <div class="content-inner">
          <header class="section-heading">
            <div>
              <p class="eyebrow">How to read the results</p>
              <h2>Same test setup, limited conclusions.</h2>
            </div>
            <p>
              We test a small, fixed set of subjects. Every game record is public, so you can
              check the results.
              <RouterLink class="text-link" :to="editionRoute('methodology', { hash: '#repetition' })">
                What the results can show →
              </RouterLink>
            </p>
          </header>
          <div class="trust-grid">
            <article>
              <span>01</span>
              <h3>Consistent setup</h3>
              <p>Models in each edition use the same subjects, number of rounds, question limit, and scoring rules.</p>
            </article>
            <article>
              <span>02</span>
              <h3>Failures stay visible</h3>
              <p>A failed round gets a fixed score. Before the question limit, a reply in the wrong format uses up a turn.</p>
            </article>
            <article>
              <span>03</span>
              <h3>Public records</h3>
              <p>Each model's results link to every subject, round, question, answer, source, cost, and time.</p>
            </article>
          </div>
        </div>
      </section>

      <section class="origin-strip site-boundary-shell">
        <div class="origin-strip-inner site-boundary">
          <div>
            <p class="eyebrow">Origin</p>
            <h2>From a holiday game to a benchmark.</h2>
          </div>
          <div>
            <p>
              Patrick Heusser and Markus Tuor came up with the idea while playing Twenty Questions
              with the kids. Patrick then designed and built the project.
            </p>
            <div class="button-row">
              <RouterLink class="button button-secondary" :to="editionRoute('about')">
                Origin and prior work
              </RouterLink>
              <RouterLink class="button button-primary" :to="editionRoute('data')">
                Explore public data
              </RouterLink>
            </div>
          </div>
        </div>
      </section>
    </template>
  </div>
</template>

<style scoped>
.home-edition-empty { padding-block: .5rem 2rem; }
.home-hero {
  position: relative;
  padding-block: clamp(1.75rem, 2vw, 2.25rem);
  overflow: hidden;
  background: var(--ink);
  color: white;
}

.home-page > .content-section {
  padding-block: clamp(2.6rem, 3.8vw, 3.4rem);
}

.home-hero-inner {
  position: relative;
  display: grid;
  width: min(100%, var(--max));
  grid-template-areas:
    "copy round"
    "details details";
  grid-template-columns: minmax(0, 1fr) minmax(26rem, 0.95fr);
  row-gap: clamp(2rem, 2.4vw, 2.5rem);
  column-gap: clamp(2rem, 3vw, 3rem);
  align-items: start;
}

.hero-grid {
  position: absolute;
  inset: 0;
  opacity: 0.075;
  background-image:
    linear-gradient(rgb(255 255 255 / 24%) 1px, transparent 1px),
    linear-gradient(90deg, rgb(255 255 255 / 24%) 1px, transparent 1px);
  background-size: 88px 88px;
  mask-image: linear-gradient(to right, black, transparent 68%);
}

.hero-copy {
  position: relative;
  grid-area: copy;
  width: min(100%, 52rem);
  padding-top: 1rem;
}

.hero-copy h1,
.origin-strip h2 {
  margin: 0;
  font-family: var(--font-display);
  font-size: clamp(3.2rem, 4.4vw, 4.3rem);
  font-weight: var(--font-weight-medium);
  letter-spacing: -0.048em;
  line-height: 0.96;
}

.hero-lead {
  max-width: 42rem;
  margin: 1.55rem 0 0;
  color: rgb(255 255 255 / 78%);
  font-family: var(--font-display);
  font-size: clamp(1.12rem, 1.6vw, 1.35rem);
  line-height: 1.5;
}

.hero-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  align-items: center;
  margin-top: 1.5rem;
}

.hero-actions .button-secondary {
  color: var(--text-inverse);
}

.home-hero-inner > :deep(.round-example) {
  grid-area: round;
  justify-self: end;
  margin-top: 0;
}

.home-hero-inner :deep(.round-score-connector) {
  height: 1.5rem;
}

.hero-details {
  display: grid;
  grid-area: details;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 1px;
  border: 1px solid rgb(255 255 255 / 16%);
  background: rgb(255 255 255 / 16%);
}

.hero-details article {
  min-width: 0;
  padding: clamp(1.4rem, 2.5vw, 2rem);
  background: rgb(12 17 27 / 88%);
}

.hero-details article > p:last-of-type {
  margin: 0;
  color: rgb(255 255 255 / 69%);
  font-size: 0.9rem;
  line-height: 1.65;
}

.hero-discussions {
  display: flex;
  gap: 1rem;
  align-items: center;
  justify-content: space-between;
  margin-top: 1.15rem;
  padding-top: 1rem;
  border-top: 1px solid rgb(255 255 255 / 16%);
}

.hero-discussions p {
  margin: 0;
  color: rgb(255 255 255 / 69%);
  font-size: var(--text-small);
  line-height: 1.5;
}

.hero-discussion-links {
  display: flex;
  flex-wrap: wrap;
  gap: 0.7rem 1rem;
  justify-content: flex-end;
}

.hero-discussions a {
  flex: 0 0 auto;
  color: var(--acid);
  font-size: var(--text-small);
  font-weight: var(--font-weight-bold);
  text-decoration: none;
}

.hero-discussions a:hover,
.hero-discussions a:focus-visible {
  text-decoration: underline;
}

.hero-details strong {
  color: white;
  font-weight: var(--font-weight-semibold);
}

.hero-detail-label {
  margin: 0 0 0.75rem;
  color: var(--acid);
  font-size: var(--text-micro);
  font-weight: var(--font-weight-bold);
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.ability-grid,
.trust-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  border: var(--rule-default);
  background: var(--line);
  gap: 1px;
}

.ability-grid article,
.trust-grid article {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr);
  grid-template-rows: auto auto;
  min-height: 9rem;
  padding: 1.5rem 1.25rem 1rem;
  column-gap: 0.85rem;
  row-gap: 0.65rem;
  align-content: center;
  background: var(--paper-bright);
}

.ability-grid article > span,
.trust-grid article > span {
  display: grid;
  grid-column: 1;
  grid-row: 1;
  align-self: center;
  width: 1.75rem;
  height: 1.75rem;
  border: var(--border-width) solid var(--text-secondary);
  border-radius: 50%;
  color: var(--ink);
  font: var(--font-weight-semibold) var(--text-micro) var(--font-sans);
  place-items: center;
}

.ability-grid h3,
.trust-grid h3 {
  grid-column: 2;
  grid-row: 1;
  align-self: center;
  margin: 0;
  font-family: var(--font-display);
  font-size: 1.4rem;
  font-weight: var(--font-weight-medium);
  line-height: 1.12;
}

.ability-grid p,
.trust-grid p {
  grid-column: 2;
  grid-row: 2;
  margin: 0;
  color: var(--muted);
  font-size: var(--text-small);
  line-height: 1.5;
}

.adjudication {
  display: grid;
  grid-template-columns: minmax(0, 0.9fr) minmax(17rem, 1fr);
  gap: clamp(2rem, 5vw, 5rem);
  align-items: start;
  margin-top: clamp(3rem, 6vw, 5rem);
  padding: clamp(2rem, 4vw, 3.5rem);
  background: var(--ink);
  color: white;
}

.adjudication .eyebrow {
  color: var(--acid);
}

.adjudication h3 {
  max-width: 12ch;
  margin: 0;
  font-family: var(--font-display);
  font-size: clamp(2.3rem, 3.8vw, 3.8rem);
  font-weight: var(--font-weight-medium);
  letter-spacing: -0.042em;
  line-height: 0.99;
}

.adjudication-summary > p {
  margin: 0;
  color: rgb(255 255 255 / 72%);
  line-height: 1.65;
}

.adjudication .text-link {
  display: inline-block;
  margin-top: 1.25rem;
  color: var(--acid);
}

.text-link {
  color: var(--blue-ink);
  font-size: var(--text-small);
  font-weight: var(--font-weight-semibold);
}

dt {
  color: var(--muted);
  font-size: var(--text-micro);
  font-weight: var(--font-weight-bold);
  text-transform: uppercase;
}

dd {
  margin: 0;
  font-family: var(--font-display);
  font-size: clamp(1.75rem, 3vw, 2.9rem);
}

.winner-card {
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(16rem, 1fr);
  gap: clamp(1.5rem, 4vw, 3.5rem);
  align-items: center;
  padding: clamp(1.25rem, 2.5vw, 2rem);
  background: var(--gradient-accent);
  color: white;
}

.winner-card h3 {
  margin: 0;
  font-family: var(--font-display);
  font-size: clamp(1.75rem, 3.4vw, 3.2rem);
  font-weight: var(--font-weight-medium);
  letter-spacing: -0.042em;
}

.winner-meta-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.4rem 1.25rem;
  margin-top: 0.6rem;
}

.winner-link {
  display: block;
  width: fit-content;
  margin-top: 0.6rem;
  color: var(--acid);
  font-weight: var(--font-weight-bold);
}

.winner-meta-row .winner-link {
  margin-top: 0;
}

.winner-note {
  max-width: 34rem;
  margin: 0.75rem 0 0;
  color: rgb(255 255 255 / 86%);
}

.winner-list {
  display: grid;
  gap: 0.6rem;
  margin: 1.2rem 0 0;
  padding: 0;
  list-style: none;
}

.winner-list li {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr);
  column-gap: 0.65rem;
  row-gap: 0.2rem;
}

.winner-list .winner-link {
  margin-top: 0;
  font-size: 1.25rem;
}

.winner-meta {
  grid-column: 2;
  color: rgb(255 255 255 / 86%);
  font-size: 0.95rem;
}

.winner-identity {
  display: flex;
  align-items: center;
  gap: 0.65rem;
}

.winner-comparison {
  font-size: 0.95rem;
}

.winner-comparison a {
  color: var(--acid);
}

.winner-comparison .rank-badge {
  margin-inline: 0.3rem 0.1rem;
}

.leaderboard-layout {
  margin-top: var(--results-section-gap);
  border: var(--rule-default);
  background: var(--paper-bright);
}

.score-chart {
  min-width: 0;
  overflow: hidden;
}

.chart-title {
  margin: 0;
  padding: clamp(1.2rem, 3vw, 2rem) clamp(1.2rem, 3vw, 2rem) 0;
  color: var(--ink);
  font-family: var(--font-display);
  font-size: clamp(2rem, 3.4vw, 3.2rem);
  font-weight: var(--font-weight-medium);
  letter-spacing: -0.04em;
  line-height: 1;
}

.chart-description {
  max-width: 52rem;
  margin: 0.55rem 0 0;
  padding: 0 clamp(1.2rem, 3vw, 2rem);
  color: var(--muted);
  font-size: var(--text-small);
}

.score-chart :deep(.score-dot-plot) {
  padding: 0 clamp(0.65rem, 1.5vw, 1rem) 0.5rem;
}

.table-wrap {
  margin-top: var(--results-section-gap);
}

.empty-results {
  padding: clamp(2rem, 5vw, 4rem);
  border: var(--rule-default);
  background: var(--paper-bright);
}

.empty-results h3 {
  margin: 0;
  font-family: var(--font-display);
  font-size: clamp(2.3rem, 5vw, 4.7rem);
  font-weight: var(--font-weight-medium);
}

.empty-results > p {
  color: var(--muted);
}

.empty-results dl {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  margin: 2rem 0 0;
  border-top: var(--rule-default);
}

.empty-results dl div {
  padding: 1rem 1rem 0;
}

.empty-results dd {
  margin-top: 0.5rem;
  font-family: inherit;
  font-size: 1rem;
}

.trust-grid {
  grid-template-columns: repeat(3, minmax(0, 1fr));
}

.origin-strip {
  padding-block: clamp(3.2rem, 6vw, 5.5rem);
  background: var(--acid);
}

.origin-strip-inner {
  display: grid;
  grid-template-columns: minmax(0, 0.8fr) minmax(20rem, 1fr);
  column-gap: clamp(2rem, 8vw, 8rem);
  row-gap: 1.25rem;
}

.origin-strip h2 {
  font-size: clamp(2.5rem, 4vw, 4rem);
}

.origin-strip-inner > div:last-child > p {
  max-width: 42rem;
  line-height: 1.7;
}

.origin-strip .button-primary {
  border-color: var(--ink);
  background: transparent;
}

@media (max-width: 940px) {
  .home-hero-inner,
  .winner-card,
  .origin-strip-inner {
    grid-template-columns: 1fr;
  }

  .home-hero-inner {
    grid-template-areas:
      "copy"
      "round"
      "details";
  }

  .home-hero-inner > :deep(.round-example) {
    justify-self: stretch;
    margin-top: 0;
  }

  .ability-grid {
    grid-template-columns: 1fr 1fr;
  }

  .adjudication {
    grid-template-columns: 1fr 1fr;
  }

}

@media (max-width: 620px) {
  .home-hero {
    padding-block: 1.75rem;
  }

  .home-hero-inner {
    gap: 1.5rem;
  }

  .hero-copy h1 {
    font-size: clamp(2.45rem, 11vw, 3.6rem);
    text-wrap: balance;
  }

  .hero-copy { padding-top: 0; }

  .hero-actions .button {
    flex: 1 0 auto;
    padding-inline: 0.5rem;
  }

  .hero-lead { margin-top: 1rem; }

  .hero-discussions {
    align-items: flex-start;
    flex-direction: column;
  }

  .hero-discussion-links {
    justify-content: flex-start;
  }

  .ability-grid,
  .trust-grid,
  .adjudication,
  .hero-details {
    grid-template-columns: 1fr;
  }

  .mobile-result-list {
    margin-top: var(--results-section-gap);
  }

  .empty-results dl {
    grid-template-columns: 1fr;
  }
}
</style>
