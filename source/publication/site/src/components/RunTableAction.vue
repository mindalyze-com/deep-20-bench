<script setup lang="ts">
import { runRoute } from "@/lib/route-location";
import { runLabel } from "@/lib/run-selection";
import { benchmarkWorkspaceView } from "@/router";

defineProps<{
  name: string;
  executionId: string;
  date?: string | null;
}>();
</script>

<template>
  <RouterLink
    class="run-table-action"
    :to="runRoute(executionId)"
    :aria-label="`Open run for ${runLabel(name, date)}`"
    @click.stop
    @mouseenter="benchmarkWorkspaceView.preload()"
    @focus="benchmarkWorkspaceView.preload()"
  >
    Open run <span aria-hidden="true">→</span>
  </RouterLink>
</template>

<style scoped>
.run-table-action {
  display: inline-flex;
  gap: 0.3rem;
  align-items: center;
  justify-content: center;
  min-height: 44px;
  color: var(--blue-ink);
  font-size: var(--text-small);
  font-weight: var(--font-weight-bold);
  text-decoration: none;
  white-space: nowrap;
}

.run-table-action:hover,
.run-table-action:focus-visible {
  text-decoration: underline;
  text-underline-offset: 0.2em;
}
</style>
