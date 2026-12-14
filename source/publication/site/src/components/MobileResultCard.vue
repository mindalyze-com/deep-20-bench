<script setup lang="ts">
import PublicationTime from "@/components/PublicationTime.vue";
import { RouterLink, type RouteLocationRaw } from "vue-router";
import RunTableAction from "@/components/RunTableAction.vue";
import RankBadge from "@/components/RankBadge.vue";

interface ResultMetric {
  label: string;
  value: string;
}

defineProps<{
  rank: number | string;
  rankTied?: boolean;
  rankNote?: string;
  executionId: string | null;
  date?: string | null;
  name: string;
  provider: string;
  metrics: ResultMetric[];
  to: RouteLocationRaw | null;
}>();
</script>

<template>
  <article
    class="mobile-result-card"
    :class="{ 'mobile-result-card--disabled': to === null }"
  >
    <div class="mobile-result-card-head">
      <RankBadge :rank="rank" :tied="rankTied" :note="rankNote" />
      <component
        :is="to === null ? 'span' : RouterLink"
        class="mobile-result-identity"
        :to="to ?? undefined"
      >
        <strong>{{ name }}</strong>
        <small>{{ provider }}</small>
        <small v-if="date"><PublicationTime :value="date" date-only /></small>
      </component>
      <span v-if="metrics[0]" class="mobile-result-primary">
        <strong>{{ metrics[0].value }}</strong>
        <small>{{ metrics[0].label }}</small>
        <RunTableAction v-if="executionId" :execution-id="executionId" :name="name" :date="date" />
      </span>
    </div>

    <dl v-if="metrics.length > 1" class="mobile-result-metrics">
      <div v-for="metric in metrics.slice(1)" :key="metric.label">
        <dt>{{ metric.label }}</dt>
        <dd>{{ metric.value }}</dd>
      </div>
    </dl>
  </article>
</template>

<style scoped>
.mobile-result-card {
  position: relative;
  isolation: isolate;
  display: block;
  overflow: hidden;
  border: var(--rule-default);
  background: var(--surface-raised);
  color: var(--text-primary);
  text-decoration: none;
  -webkit-tap-highlight-color: transparent;
  transition:
    background-color 140ms ease,
    box-shadow 140ms ease;
}

.mobile-result-card:not(.mobile-result-card--disabled):hover,
.mobile-result-card:not(.mobile-result-card--disabled):active,
.mobile-result-card:not(.mobile-result-card--disabled):focus-within {
  background: var(--surface-accent-soft);
  box-shadow: inset 4px 0 0 var(--blue);
}

.mobile-result-card:has(.run-table-action:focus-visible) {
  outline: var(--focus-ring);
  outline-offset: 3px;
}

.mobile-result-card-head {
  display: grid;
  grid-template-columns: 2.25rem minmax(0, 1fr) auto;
  gap: 0.6rem;
  align-items: center;
  padding: 0.7rem 0.8rem 0.55rem;
}

.mobile-result-identity {
  position: relative;
  z-index: 1;
  display: grid;
  align-content: center;
  min-height: 44px;
  text-decoration: none;
  min-width: 0;
}

.mobile-result-identity strong,
.mobile-result-identity small {
  display: block;
  overflow-wrap: anywhere;
}

.mobile-result-identity strong {
  color: var(--blue-ink);
  font-size: 0.9rem;
  font-weight: var(--font-weight-bold);
}

.mobile-result-identity small,
.mobile-result-primary small {
  margin-top: 0.15rem;
  color: var(--muted);
  font-size: var(--text-micro);
  font-weight: var(--font-weight-semibold);
}

.mobile-result-primary {
  display: grid;
  justify-items: end;
  text-align: right;
}

.mobile-result-primary strong {
  font-family: var(--font-display);
  font-size: 1.35rem;
  font-variant-numeric: tabular-nums;
  font-weight: var(--font-weight-medium);
  line-height: 1;
}

a.mobile-result-identity:hover strong {
  text-decoration: underline;
}

/* The card opens the dated report. Its model name remains a separate summary link. */
.run-table-action {
  min-height: 0;
  padding-top: 0.3rem;
  font-size: var(--text-caption);
}

.run-table-action::before {
  position: absolute;
  inset: 0;
  content: "";
}

/* Secondary metrics share one aligned row; gaps instead of dividers keep columns even. */
.mobile-result-metrics {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0.75rem;
  margin: 0;
  padding: 0.5rem 0.8rem 0.65rem;
  border-top: var(--rule-subtle);
}

.mobile-result-metrics div {
  min-width: 0;
}

.mobile-result-metrics dt {
  color: var(--muted);
  font-size: var(--text-micro);
  font-weight: var(--font-weight-bold);
  letter-spacing: 0.04em;
  line-height: 1.3;
  text-transform: uppercase;
}

.mobile-result-metrics dd {
  margin: 0.15rem 0 0;
  font-family: var(--font-body);
  font-size: 0.82rem;
  font-weight: var(--font-weight-bold);
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}

@media (max-width: 360px) {
  .mobile-result-metrics {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
</style>
