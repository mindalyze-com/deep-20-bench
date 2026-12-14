<script setup lang="ts">
import { formatCount, number } from "@/lib/format";
import { comparisonRoute, episodeRoute } from "@/lib/route-location";
import type { PublicSubjectScore } from "@/lib/types";

defineProps<{
  scores: PublicSubjectScore[];
  modelCount: number;
  failureScore: number;
  editionId: string;
}>();
</script>

<template>
  <section id="subject-scores" tabindex="-1" aria-labelledby="subject-scores-title">
    <p class="eyebrow">Scores by subject</p>
    <h2 id="subject-scores-title">Which subjects took the most questions?</h2>
    <p class="explanation">
      We compare {{ formatCount(modelCount, "model") }} using each model’s latest ranked run.
      A failed round scores {{ failureScore }}. Lower scores are better.
      Each example links to one of the shortest solved rounds for that subject.
    </p>
    <table aria-labelledby="subject-scores-title">
      <thead>
        <tr>
          <th scope="col">Subject</th>
          <th scope="col" class="average">Average score</th>
          <th scope="col" class="solved">Solved</th>
          <th scope="col" class="example">Example round</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="item in scores" :key="item.target_id">
          <th scope="row">{{ item.display_name }}</th>
          <td class="average">
            <span class="score">
              <span class="track" aria-hidden="true">
                <span :style="{ width: `${100 * Number(item.average_questions) / failureScore}%` }" />
              </span>
              {{ number(item.average_questions) }}
            </span>
          </td>
          <td class="solved">{{ item.successful }} of {{ item.round_count }}</td>
          <td class="example">
            <RouterLink
              v-if="item.shortest_solved"
              :to="episodeRoute(item.shortest_solved.execution_id, item.target_id, item.shortest_solved.trial_id)"
            >
              <span class="visually-hidden">{{ item.display_name }} · </span>
              {{ item.shortest_solved.model_name }} · {{ formatCount(item.shortest_solved.counted_questions, "question") }}
            </RouterLink>
            <span v-else>No solved round</span>
          </td>
        </tr>
      </tbody>
    </table>
    <RouterLink class="compare" :to="comparisonRoute([], editionId)">Compare models and rounds →</RouterLink>
  </section>
</template>

<style scoped>
section {
  margin-top: 2rem;
  padding-top: 1.5rem;
  border-top: var(--rule-default);
  scroll-margin-top: 6rem;
}

h2 { margin: 0.5rem 0; }
.explanation {
  max-width: 74ch;
  margin: 0 0 1.25rem;
  color: var(--text-secondary);
  line-height: 1.55;
}

table {
  width: 100%;
  border-collapse: collapse;
  text-align: left;
  font-size: var(--text-small);
  font-variant-numeric: tabular-nums;
}

th, td { padding: 0.6rem; border-bottom: var(--rule-default); }
thead th { background: var(--surface-page); color: var(--text-secondary); }
tbody th { font-weight: var(--font-weight-semibold); }
.average, .solved { text-align: right; }
.average { width: 30%; }
.score {
  display: grid;
  grid-template-columns: 1fr 3.25rem;
  align-items: center;
  font-weight: var(--font-weight-semibold);
}
.track { background: var(--surface-accent-soft); }
.track, .track span { display: block; height: 0.5rem; border-radius: 2px; }
.track span { background: var(--blue); }
.example { padding-left: 1.5rem; }
td.example { padding-block: 0; }
a {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  color: var(--blue-ink);
  text-underline-offset: 0.2em;
}
.compare { margin-top: 0.5rem; font-weight: var(--font-weight-semibold); }

@media (max-width: 760px) {
  tr {
    display: grid;
    grid-template-columns: 1fr 5.5rem 5rem;
    align-items: center;
    border-bottom: var(--rule-default);
  }
  th, td { padding: 0.5rem 0.25rem; border: none; }
  thead { background: var(--surface-page); }
  thead .example, .track { display: none; }
  .average { width: auto; }
  .score { display: block; }
  td.example { grid-column: 1 / -1; padding-left: 0.25rem; }
  td.example a { display: flex; }
}
</style>
