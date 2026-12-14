<script setup lang="ts">
import { editionRoute, modelRoute } from "@/lib/route-location";
import {
  computed,
  onActivated,
  provide,
  watch,
} from "vue";
import { useRoute } from "vue-router";

import ErrorState from "@/components/ErrorState.vue";
import LoadingState from "@/components/LoadingState.vue";
import ModelName from "@/components/ModelName.vue";
import QuestionScore from "@/components/QuestionScore.vue";
import WorkspaceProgress from "@/components/WorkspaceProgress.vue";
import { getRun, getSubject, peekRun, modelSlug } from "@/lib/api";
import { contractStatusLabel, number, percent } from "@/lib/format";
import { setRouteContext } from "@/lib/route-context";
import { useKeyedPublicationLoad } from "@/lib/use-keyed-publication-load";
import { runWorkspaceKey } from "@/lib/workspace-context";
import { subjectWorkspaceView } from "@/router";

import RunOverviewPane from "./RunOverviewPane.vue";

const route = useRoute();
const executionId = computed(() => String(route.params.executionId ?? ""));
const { document, loading, error, reload } = useKeyedPublicationLoad({
  parameters: (): [string] => [executionId.value],
  load: getRun,
  initial: () => peekRun(executionId.value),
  fallbackError: "The run could not be loaded.",
  onLoaded: () => applyRunContext(),
});
const run = computed(() => document.value?.run ?? null);
const summarySlug = computed(() => run.value && modelSlug(run.value.model_id));
const subjects = computed(() => document.value?.subjects ?? []);
const selectedTargetId = computed(() =>
  typeof route.params.targetId === "string" ? route.params.targetId : null,
);
const isRunOverview = computed(() => route.name === "run");
const isEpisode = computed(() => route.name === "episode");

provide(runWorkspaceKey, {
  document,
  run,
  subjects,
  loading,
});

const applyRunContext = (): void => {
  const current = run.value;
  if (current === null || route.name !== "run") return;
  setRouteContext({
    title: current.model_name,
    description: `Official Deep20Bench results for ${current.model_name}: ${number(current.question_score)} question score across ${current.terminal_trials} rounds, ${percent(current.success_rate)} solved.`,
    level: "Run workspace",
    position: `${subjects.value.length} subjects`,
    crumbs: [
      { label: "Results", to: editionRoute('results') },
      { label: current.model_name },
    ],
    previous: null,
    next: null,
  });
};

const warmSubject = (targetId: string): void => {
  subjectWorkspaceView.preload();
  void getSubject(executionId.value, targetId);
};

watch(() => route.name, applyRunContext);
onActivated(applyRunContext);
subjectWorkspaceView.preload();
</script>

<template>
  <div
    id="route-content"
    class="benchmark-workspace"
    :class="{ 'is-run-overview': isRunOverview, 'is-episode': isEpisode }"
    tabindex="-1"
  >
    <LoadingState v-if="loading && document === null" label="Loading run workspace" />
    <ErrorState v-else-if="error && document === null" :message="error" @retry="reload" />

    <template v-else-if="run">
      <aside class="model-rail" aria-label="Run subjects">
        <div class="model-rail-heading">
          <RouterLink class="rail-back" :to="editionRoute('results')">
            <span aria-hidden="true">←</span>
            Official results
          </RouterLink>
          <p class="eyebrow">Model under test</p>
          <h2><ModelName :name="run.model_name" compact dark /></h2>
          <RouterLink class="rail-model-link" :to="summarySlug ? modelRoute(summarySlug) : editionRoute('models')">
            {{ summarySlug ? "Model summary" : "All models" }} →
          </RouterLink>
          <div v-if="!isRunOverview" class="rail-score">
            <QuestionScore
              :score="run.question_score"
              :max-questions="run.max_questions"
              label="Question score"
              variant="metric"
              theme="dark"
            />
          </div>
        </div>

        <RouterLink
          class="run-overview-link"
          :to="{ name: 'run', params: { executionId: run.execution_id } }"
          :aria-current="isRunOverview ? 'page' : undefined"
        >
          <span class="rail-item-index" aria-hidden="true">00</span>
          <span>
            <strong>Run overview</strong>
            <small>{{ run.terminal_trials }} rounds · {{ number(run.question_score) }} avg questions</small>
          </span>
        </RouterLink>

        <div class="subject-list-heading">
          <p class="eyebrow">Subjects · {{ subjects.length }}</p>
          <span class="status-legend" aria-label="Reply format by subject">
            <span><i class="clean" aria-hidden="true"></i> No format errors</span>
            <span><i class="breached" aria-hidden="true"></i> Format errors</span>
          </span>
        </div>

        <nav class="subject-rail-list" aria-label="Subjects in this run">
          <RouterLink
            v-for="(subject, index) in subjects"
            :key="subject.target_id"
            :to="{
              name: 'subject',
              params: {
                executionId: run.execution_id,
                targetId: subject.target_id,
              },
            }"
            :aria-current="
              selectedTargetId === subject.target_id ? 'page' : undefined
            "
            @mouseenter="warmSubject(subject.target_id)"
            @focus="warmSubject(subject.target_id)"
          >
            <span class="rail-item-index">{{ String(index + 1).padStart(2, "0") }}</span>
            <span class="rail-item-copy">
              <strong>{{ subject.display_name }}</strong>
              <small>
                {{ number(subject.average_questions) }} avg ·
                {{ subject.successful }}/{{ run.iterations }} solved
              </small>
            </span>
            <span
              class="rail-status"
              :class="{
                breached: subject.contract.status === 'breached',
                clean: subject.contract.status === 'clean',
              }"
              aria-hidden="true"
            ></span>
            <span class="visually-hidden">
              Format: {{ contractStatusLabel(subject.contract.status) }}.
            </span>
            <span class="rail-link-arrow" aria-hidden="true">→</span>
          </RouterLink>
        </nav>
      </aside>

      <section class="workspace-stage" :aria-busy="loading">
        <WorkspaceProgress :active="loading" />
        <RunOverviewPane v-if="isRunOverview" />
        <RouterView v-else />
      </section>
    </template>
  </div>
</template>

<style scoped>
.benchmark-workspace {
  display: grid;
  grid-template-columns: 18rem minmax(0, 1fr);
  height: 100%;
  min-height: 0;
  overflow: hidden;
  background: var(--paper);
}

.model-rail {
  display: grid;
  grid-template-rows: max-content max-content max-content minmax(min-content, 1fr);
  min-width: 0;
  min-height: 0;
  overflow-x: hidden;
  overflow-y: auto;
  overscroll-behavior-y: contain;
  scrollbar-width: thin;
  border-right: var(--rule-inverse-subtle);
  background: var(--surface-inverse);
  color: var(--text-inverse);
}

.model-rail-heading {
  padding: 1.4rem 1.35rem 1.25rem;
  border-bottom: var(--rule-inverse-subtle);
}

.rail-back {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  margin-bottom: 1.7rem;
  color: var(--text-inverse-subtle);
  font-size: var(--text-caption);
  font-weight: var(--font-weight-bold);
  text-decoration: none;
}

.rail-back:hover {
  color: var(--text-inverse);
}

.rail-model-link {
  display: inline-flex;
  min-height: 44px;
  align-items: center;
  color: var(--text-inverse-subtle);
  font-size: var(--text-caption);
  font-weight: var(--font-weight-bold);
  text-decoration: none;
}

.rail-model-link:hover,
.rail-model-link:focus-visible {
  color: var(--text-inverse);
}

.model-rail-heading .eyebrow {
  margin-bottom: 0.55rem;
  color: var(--acid);
  font-size: var(--text-caption);
}

.model-rail-heading h2 {
  margin: 0;
  font-family: var(--font-display);
  font-size: clamp(1.7rem, 2vw, 2.1rem);
  font-weight: var(--font-weight-medium);
  letter-spacing: -0.045em;
  line-height: 0.95;
}

.model-rail-heading h2 :deep(.model-name) {
  row-gap: 0.3rem;
}

.rail-score {
  margin-top: 1.2rem;
}

.rail-score :deep(.question-score) {
  gap: 0.15rem;
}

.rail-score :deep(.question-score strong) {
  font-size: 2.25rem;
}

.run-overview-link,
.subject-rail-list a {
  position: relative;
  display: grid;
  gap: 0.7rem;
  align-items: center;
  min-height: 58px;
  padding: 0.75rem 1rem;
  border-bottom: var(--rule-inverse-subtle);
  color: var(--text-inverse-muted);
  text-decoration: none;
}

.run-overview-link {
  grid-template-columns: 1.6rem minmax(0, 1fr) auto;
}

.subject-rail-list a {
  grid-template-columns: 1.6rem minmax(0, 1fr) auto auto;
}

.run-overview-link:hover,
.subject-rail-list a:hover {
  background: rgb(255 255 255 / 15%);
  color: var(--text-inverse);
}

.run-overview-link:active,
.subject-rail-list a:active {
  background: rgb(255 255 255 / 12%);
}

.run-overview-link:focus-visible,
.subject-rail-list a:focus-visible {
  z-index: 1;
  outline: 3px solid var(--acid);
  outline-offset: -3px;
}

.run-overview-link[aria-current="page"],
.subject-rail-list a[aria-current="page"] {
  background: var(--paper);
  color: var(--ink);
}

.run-overview-link[aria-current="page"]::before,
.subject-rail-list a[aria-current="page"]::before {
  position: absolute;
  inset: 0 auto 0 0;
  width: 4px;
  background: var(--acid);
  content: "";
}

.subject-rail-list {
  min-height: 0;
}

.subject-list-heading {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 0.4rem;
  align-items: start;
  min-height: 42px;
  padding: 0.65rem 0.9rem;
  border-bottom: var(--rule-inverse-subtle);
  background: rgb(0 0 0 / 10%);
}

.subject-list-heading .eyebrow {
  margin: 0;
  color: var(--acid);
}

.subject-list-heading strong {
  color: var(--text-inverse-subtle);
  font-size: var(--text-caption);
  font-weight: var(--font-weight-bold);
}

.status-legend {
  display: flex;
  flex-wrap: wrap;
  column-gap: 0.8rem;
  row-gap: 0.35rem;
  line-height: 1.35;
  color: var(--text-inverse-subtle);
  font-size: var(--text-caption);
  font-weight: var(--font-weight-bold);
}

.status-legend > span {
  display: inline-flex;
  flex: 0 0 auto;
  gap: 0.25rem;
  align-items: center;
  white-space: nowrap;
}

.status-legend i {
  flex: 0 0 7px;
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--line);
}

.status-legend i.clean {
  background: var(--state-clean);
}

.status-legend i.breached {
  background: var(--coral);
}

.rail-item-index {
  color: currentColor;
  font-family: var(--font-mono);
  font-size: var(--text-caption);
  opacity: 0.52;
}

.rail-item-copy,
.run-overview-link > span:nth-child(2) {
  display: grid;
  min-width: 0;
  gap: 0.18rem;
}

.rail-item-copy strong,
.run-overview-link strong {
  overflow: hidden;
  font-size: var(--text-micro);
  font-weight: var(--font-weight-bold);
  text-overflow: ellipsis;
  white-space: nowrap;
}

.rail-item-copy small,
.run-overview-link small {
  overflow: hidden;
  color: currentColor;
  font-size: var(--text-caption);
  opacity: 0.82;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.rail-status {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--line);
}

.rail-status.clean {
  background: var(--state-clean);
}

.rail-status.breached {
  background: var(--coral);
}

.rail-link-arrow {
  color: var(--acid);
  font-size: 1.05rem;
  font-weight: var(--font-weight-bold);
  transition: transform 140ms ease;
}

.subject-rail-list a:hover .rail-link-arrow,
.subject-rail-list a:focus-visible .rail-link-arrow {
  transform: translateX(3px);
}

.benchmark-workspace.is-run-overview .model-rail-heading {
  padding: 0.8rem 1rem 0.7rem;
}

.benchmark-workspace.is-run-overview .rail-back {
  margin-bottom: 0.7rem;
}

.benchmark-workspace.is-run-overview .model-rail-heading .eyebrow {
  margin-bottom: 0.3rem;
}

.benchmark-workspace.is-run-overview .run-overview-link {
  min-height: 50px;
  padding-block: 0.45rem;
}

.benchmark-workspace.is-run-overview .subject-list-heading {
  min-height: 36px;
  padding-block: 0.45rem;
}

.benchmark-workspace.is-run-overview .subject-rail-list {
  display: grid;
  grid-auto-rows: minmax(44px, 1fr);
}

.benchmark-workspace.is-run-overview .subject-rail-list a {
  height: auto;
  min-height: 44px;
  padding-block: 0.45rem;
}

.workspace-stage {
  position: relative;
  min-width: 0;
  min-height: 0;
  overflow: hidden;
}

@media (max-width: 1080px) {
  .benchmark-workspace {
    grid-template-columns: 15.5rem minmax(0, 1fr);
  }
}

/* A round transcript gets the full width; the subject rail and breadcrumbs lead back. */
@media (min-width: 761px) {
  .benchmark-workspace.is-episode {
    grid-template-columns: minmax(0, 1fr);
  }

  .benchmark-workspace.is-episode .model-rail {
    display: none;
  }
}

@media (max-width: 1280px) {
  .benchmark-workspace:not(.is-run-overview) {
    grid-template-columns: minmax(0, 1fr);
  }

  .benchmark-workspace:not(.is-run-overview) .model-rail {
    display: none;
  }
}

@media (max-width: 760px) {
  .benchmark-workspace {
    display: block;
    grid-template-columns: minmax(0, 1fr);
    height: auto;
    overflow: visible;
  }

  .model-rail {
    display: none;
  }

  .workspace-stage {
    overflow: visible;
  }
}
</style>
