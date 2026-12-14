<script setup lang="ts">
import { onActivated } from "vue";

import { setRouteContext } from "@/lib/route-context";

const applyRouteContext = (): void => {
  setRouteContext({
    title: "Page not found",
    description: "This Deep20Bench page does not exist.",
    level: null,
    position: null,
    crumbs: [],
    previous: null,
    next: null,
  });
};

applyRouteContext();
onActivated(applyRouteContext);
</script>

<template>
  <section id="route-content" class="page not-found" tabindex="-1">
    <p class="eyebrow">404</p>
    <h1>Page not found.</h1>
    <p>Check the address or find a model in the latest results.</p>
    <div class="button-row">
      <RouterLink class="button button-primary" to="/">Go home</RouterLink>
      <RouterLink class="button button-secondary" to="/results/">
        View results
      </RouterLink>
      <RouterLink class="button button-secondary" to="/models/">
        All models
      </RouterLink>
    </div>
  </section>
</template>

<style scoped>
.not-found {
  min-height: 55vh;
  padding: clamp(3rem, 7vw, 6rem) max(var(--gutter), calc((100vw - var(--max)) / 2));
  background: var(--ink);
  color: white;
}

.not-found h1 {
  max-width: 10ch;
  margin: 0;
  font-family: var(--font-display);
  font-size: clamp(3.6rem, 9vw, 8rem);
  font-weight: var(--font-weight-medium);
  letter-spacing: -0.065em;
  line-height: 0.9;
}

.not-found > p:not(.eyebrow) {
  max-width: 38rem;
  margin: 2rem 0 0;
  color: rgb(255 255 255 / 63%);
  line-height: 1.65;
}

.not-found .button-secondary {
  color: white;
}
</style>
