<script setup lang="ts">
defineProps<{ message: string }>();
defineEmits<{ retry: [] }>();
</script>

<template>
  <section class="error-state" role="alert">
    <p class="eyebrow">Data unavailable</p>
    <h1>We could not load this page.</h1>
    <p>{{ message }}</p>
    <button class="button button-primary" type="button" @click="$emit('retry')">
      Try again
    </button>
  </section>
</template>
