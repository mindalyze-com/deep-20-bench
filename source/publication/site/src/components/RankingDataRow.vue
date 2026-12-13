<script setup lang="ts">
import type { RouteLocationRaw } from "vue-router";

import ModelRunLink from "@/components/ModelRunLink.vue";
import RankBadge from "@/components/RankBadge.vue";

defineProps<{
  executionId: string | null;
  rank: string | number | null;
  date?: string | null;
  name: string;
  meta: string;
  to: RouteLocationRaw | null;
}>();
</script>

<template>
  <tr>
    <td class="rank-column"><RankBadge :rank="rank" /></td>
    <td class="model-column">
      <ModelRunLink v-if="to !== null && executionId" :execution-id="executionId" :to="to" :name="name" :meta="meta" :date="date" />
      <template v-else>
        <strong>{{ name }}</strong>
        <small>{{ meta }}</small>
      </template>
    </td>
    <slot></slot>
  </tr>
</template>
