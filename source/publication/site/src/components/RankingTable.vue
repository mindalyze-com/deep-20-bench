<script setup lang="ts">
withDefaults(defineProps<{ label: string; minWidth?: string; tableClass?: string }>(), {
  minWidth: "760px",
  tableClass: "",
});
</script>

<template>
  <h2 id="run-list" tabindex="-1">{{ label }}</h2>
  <div
    class="table-wrap ranking-table-wrap results-table-wrap"
    :aria-label="label"
  >
    <table
      class="data-table ranking-table results-table"
      :class="tableClass"
      :style="{ minWidth }"
    >
      <caption class="visually-hidden">{{ label }}</caption>
      <slot></slot>
    </table>
  </div>
</template>

<style scoped>
h2 {
  margin: 1.75rem 0 0.85rem;
  font-size: 1.2rem;
  scroll-margin-top: 1rem;
}
</style>
