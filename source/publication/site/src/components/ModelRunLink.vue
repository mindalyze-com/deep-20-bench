<script setup lang="ts">
import PublicationTime from "@/components/PublicationTime.vue";
import type { RouteLocationRaw } from "vue-router";

import RunTableAction from "@/components/RunTableAction.vue";
import { modelView } from "@/router";

defineProps<{
  executionId: string;
  date?: string | null;
  name: string;
  meta?: string;
  to: RouteLocationRaw;
}>();
</script>

<template>
  <div class="model-run-link">
    <RouterLink
      class="result-row-link model-run-link-copy"
      :to="to"
      :aria-label="`View results for ${name}`"
      @click.stop
      @mouseenter="modelView.preload()"
      @focus="modelView.preload()"
    >
      <span class="model-run-link-name">{{ name }}</span>
      <span v-if="meta" class="model-run-link-meta">{{ meta }}</span>
      <PublicationTime v-if="date" class="run-date" :value="date" date-only />
    </RouterLink>
    <RunTableAction :execution-id="executionId" :name="name" :date="date" />
  </div>
</template>

<style scoped>
.model-run-link {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 0.65rem;
  align-items: center;
  line-height: 1.3;
  white-space: normal;
}

.model-run-link-copy {
  display: grid;
  align-content: center;
  min-height: 44px;
  min-width: 0;
  gap: 0.12rem;
  color: var(--blue-ink);
  text-decoration: none;
  overflow-wrap: anywhere;
}

.model-run-link-name {
  font-weight: var(--font-weight-bold);
}

.model-run-link-copy:hover .model-run-link-name {
  text-decoration: underline;
  text-underline-offset: 0.18em;
}

.model-run-link-meta,
.run-date {
  color: var(--text-secondary);
  font-size: var(--text-caption);
  font-weight: var(--font-weight-medium);
}
</style>
