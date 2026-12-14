<script setup lang="ts">
import { computed, onMounted, ref } from "vue";

import ErrorState from "@/components/ErrorState.vue";
import LoadingState from "@/components/LoadingState.vue";
import PublicationTime from "@/components/PublicationTime.vue";
import ModelName from "@/components/ModelName.vue";
import RunTableAction from "@/components/RunTableAction.vue";
import RankBadge from "@/components/RankBadge.vue";
import { getModelIndex, peekModelIndex } from "@/lib/api";
import { number } from "@/lib/format";
import { editionRoute, modelRoute } from "@/lib/route-location";
import { usePageRouteContext } from "@/lib/route-context";
import { useEditionContext } from "@/lib/use-edition-context";
import { useKeyedPublicationLoad } from "@/lib/use-keyed-publication-load";
import { modelView } from "@/router";

const { editionId, selectedEdition } = useEditionContext();
const { document, loading, error, reload } = useKeyedPublicationLoad({
  parameters: (): [string] => [editionId.value],
  load: getModelIndex,
  initial: () => peekModelIndex(editionId.value),
  fallbackError: "The model list could not be loaded.",
});
const interactive = ref(false);
onMounted(() => { interactive.value = true; });
const search = ref("");
const models = computed(() => {
  const query = search.value.trim().toLowerCase();
  return (document.value?.models ?? []).filter(({ model }) =>
    `${model.display_name} ${model.provider}`.toLowerCase().includes(query));
});
const editionLabel = computed(() => selectedEdition.value?.label ?? editionId.value);
usePageRouteContext({
  title: "Models",
  description: "Every model with an official Deep20Bench result, with a link to its summary.",
});
</script>

<template>
  <div id="route-content" class="page model-index-page" tabindex="-1">
    <LoadingState v-if="loading && document === null" label="Loading models" />
    <ErrorState v-else-if="error && document === null" :message="error" @retry="reload" />

    <template v-else-if="document !== null">
      <section class="page-hero site-boundary-shell">
        <div class="page-hero-inner site-boundary">
          <div>
            <p class="eyebrow">Models · Edition {{ editionLabel }}</p>
            <h1>All models.</h1>
          </div>
          <div class="lede">
            <p>
              {{ document.models.length }} models, A to Z. Select a model for its history
              or open its latest run to read the rounds.
              <RouterLink :to="editionRoute('results')">View leaderboard →</RouterLink>
            </p>
          </div>
        </div>
      </section>

      <section class="content-section" aria-labelledby="model-list-title">
        <div class="content-inner">
          <h2 id="model-list-title" class="visually-hidden">All models, A to Z</h2>
          <div v-if="interactive" class="model-filter">
            <input v-model="search" type="search" aria-label="Find a model" placeholder="Search by model or provider" />
            <span role="status">{{ models.length }} of {{ document.models.length }} models</span>
          </div>
          <p v-if="!models.length">No matching models. Try another name or provider.</p>
          <div v-else class="table-wrap">
            <table class="data-table model-index-table stacked-table">
              <thead>
                <tr>
                  <th scope="col">Model</th>
                  <th scope="col">Latest completion</th>
                  <th scope="col" data-numeric>Runs</th>
                  <th scope="col" data-numeric>Rank</th>
                  <th scope="col" data-numeric>Question score</th>
                  <th scope="col" data-numeric>Rounds solved</th>
                  <th scope="col">Report</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="entry in models" :key="entry.slug">
                  <th scope="row">
                    <RouterLink
                      :to="modelRoute(entry.slug, editionId)"
                      @mouseenter="modelView.preload()"
                      @focus="modelView.preload()"
                    >
                      <ModelName :name="entry.model.display_name" compact />
                    </RouterLink>
                  </th>
                  <td class="model-date"><span class="cell-label">Latest</span><PublicationTime v-if="entry.completed_at" :value="entry.completed_at" date-only /></td>
                  <td data-numeric><span class="cell-label">Runs</span>{{ entry.run_count ?? 1 }}</td>
                  <td data-numeric><span class="cell-label">Rank</span><RankBadge :rank="entry.rank" /></td>
                  <td data-numeric><span class="cell-label">Score</span>{{ number(entry.question_score) }}</td>
                  <td data-numeric><span class="cell-label">Solved</span>{{ entry.successful }}/{{ entry.terminal_trials }}</td>
                  <td><RunTableAction :execution-id="entry.execution_id" :name="entry.model.display_name" :date="entry.completed_at" /></td>
                </tr>
              </tbody>
            </table>
          </div>
          <p class="model-index-note">Lower question scores are better.</p>
        </div>
      </section>
    </template>
  </div>
</template>

<style scoped>
.page-hero { padding-block: clamp(2rem, 4vw, 4rem); }
.page-hero-inner { align-items: center; gap: 0.75rem; }
.page-hero h1 { max-width: none; }
.lede p { margin: 0; }
.lede a { display: flex; align-items: center; width: fit-content; min-height: 44px; color: var(--acid); }
.content-section { padding-top: 1.5rem; }
.model-filter {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem 1rem;
  align-items: center;
  margin-bottom: 1rem;
  color: var(--text-secondary);
  font-size: var(--text-small);
}
.model-filter input {
  min-width: 0;
  flex: 1 1 12rem;
  max-width: 26rem;
  min-height: 44px;
  padding: 0.6rem 0.85rem;
  border: var(--rule-strong);
  background: var(--surface-raised);
  color: var(--ink);
  font-size: 1rem;
}
.model-index-table tbody :is(th,td) { vertical-align: middle; padding-block: 0.45rem; }
.model-index-table tbody a { display: inline-flex; align-items: center; min-height: 44px; }
@media (max-width: 900px) {
  .model-index-table tbody tr { grid-template-columns: repeat(4, minmax(0, 1fr)); }
  .model-index-table .model-date { grid-row: 3; grid-column: 1 / 3; align-self: center; }
  .model-index-table tbody td:last-child { grid-row: 3; grid-column: 3 / -1; justify-content: end; }
  .model-index-table tbody td:not(.model-date) .cell-label { margin-bottom: 0.35rem; }
  .model-index-table tbody td:nth-child(4) :deep(.rank-badge) { min-width: 0; min-height: 0; border: 0; font: inherit; }
}

.model-index-note {
  margin-top: 0.75rem;
  color: var(--text-secondary);
  font-size: var(--text-small);
}
</style>
