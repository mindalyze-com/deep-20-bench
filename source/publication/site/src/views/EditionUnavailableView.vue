<script setup lang="ts">
import { editionsIndex } from "@/lib/api";
</script>
<template>
  <div id="route-content" class="content-section recovery-page" tabindex="-1">
    <div class="content-inner">
      <p class="eyebrow">Editions</p>
      <h1>Benchmark edition unavailable</h1>
      <p>Choose an available edition to see its results.</p>
      <div class="button-row">
        <RouterLink v-for="edition in editionsIndex?.editions ?? []" :key="edition.edition_id"
          class="button" :class="edition.status === 'current' ? 'button-primary' : 'button-secondary'" :to="{ name: 'home', params: { editionId: edition.edition_id } }">
          View edition {{ edition.label }}
        </RouterLink>
        <RouterLink v-if="!editionsIndex" class="button button-primary" to="/">Go home</RouterLink>
      </div>
    </div>
  </div>
</template>
