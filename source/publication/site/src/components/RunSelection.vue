<script setup lang="ts">
import { useRoute } from "vue-router";

import { editionRoute } from "@/lib/route-location";
import { useRunSelection } from "@/lib/run-selection";

const route = useRoute();
const { allRuns, select } = useRunSelection();
</script>

<template>
  <div class="site-boundary-shell">
    <div class="run-selection site-boundary">
      <div class="run-selection-buttons" role="group" aria-label="Displayed runs">
        <button :aria-pressed="!allRuns" @click="select(false)">Latest per model</button>
        <button :aria-pressed="allRuns" @click="select(true)">All dated runs</button>
      </div>
      <p v-if="allRuns">Only the latest run for each model counts toward its current rank.</p>
      <nav aria-label="Explore results">
        <RouterLink :to="editionRoute('models')">All models</RouterLink>
        <a v-if="route.name === 'results'" href="#score-chart">Score chart ↓</a>
        <a v-else href="#run-list">Run list ↓</a>
      </nav>
    </div>
  </div>
</template>

<style scoped>
.run-selection,
.run-selection-buttons,
nav {
  display: flex;
  align-items: center;
  gap: 0 1.25rem;
}

.run-selection {
  padding-block: 0.75rem 0.25rem;
  flex-wrap: wrap;
  font-size: var(--text-small);
  color: var(--text-secondary);
}

.run-selection-buttons {
  border: var(--rule-default);
  border-radius: 6px;
  padding: 3px;
  gap: 3px;
  background: var(--paper-bright);
}

button {
  min-height: 44px;
  border: 0;
  border-radius: 3px;
  padding: 0.5rem 0.85rem;
  font: inherit;
  font-weight: var(--font-weight-semibold);
  background: transparent;
  cursor: pointer;
  color: inherit;
}

button[aria-pressed="true"] {
  background: var(--ink);
  color: white;
}

p { margin: 0; }
nav { margin-left: auto; }
a {
  display: inline-flex;
  min-height: 44px;
  align-items: center;
  color: var(--blue-ink);
  font-weight: var(--font-weight-semibold);
  text-underline-offset: 0.2em;
}

@media (max-width: 600px) {
  .run-selection-buttons,
  nav { width: 100%; }
  button { flex: 1; padding-inline: 0.25rem; }
  nav { justify-content: space-between; }
  .run-selection { padding-bottom: 0; margin-bottom: -0.6rem; }
  p { padding-top: 0.5rem; }
}
</style>
