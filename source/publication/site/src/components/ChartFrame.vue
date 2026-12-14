<script setup lang="ts">
import { ref } from "vue";

import type { ChartLoadState } from "@/lib/use-responsive-echart";

defineProps<{ state: ChartLoadState; retryLabel?: string }>();
const emit = defineEmits<{ retry: [] }>();
const frame = ref<HTMLElement | null>(null);

const retry = (): void => {
  frame.value?.focus({ preventScroll: true });
  emit("retry");
};
</script>

<template>
  <div ref="frame" class="chart-frame" :data-state="state" tabindex="-1">
    <div class="chart-frame-plot" :hidden="state === 'error'" :aria-busy="state === 'loading'">
      <slot></slot>
    </div>
    <div v-if="state !== 'ready'" class="chart-frame-status">
      <p role="status">
        {{ state === 'loading' ? 'Loading chart…' : 'The chart could not be loaded.' }}
      </p>
      <button
        v-if="state === 'error'"
        type="button"
        class="button button-secondary"
        :aria-label="retryLabel"
        @click="retry"
      >Retry chart</button>
    </div>
  </div>
</template>

<style scoped>
.chart-frame {
  position: relative;
  min-width: 0;
}

.chart-frame-plot {
  position: relative;
}

.chart-frame-status {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.25rem 1rem;
  padding: 0.65rem 0.5rem;
  color: var(--text-secondary);
  font-size: var(--text-small);
}

.chart-frame-status p {
  margin: 0;
}

.chart-frame[data-state="loading"] .chart-frame-status {
  position: absolute;
  inset: 0 0 auto;
}
</style>
