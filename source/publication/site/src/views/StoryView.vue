<script setup lang="ts">
import { editionsIndex, modelSlug } from "@/lib/api";
import { editionRoute, modelRoute, runRoute } from "@/lib/route-location";
import { computed, nextTick, onActivated, onMounted, ref } from "vue";

import { setRouteContext } from "@/lib/route-context";

const newsEntries = [
  {
    date: "2026-12-12",
    displayDate: "12 December 2026",
    title: "GPT-6.3 Astra (high) averages 13.83 questions in edition 1.1.",
    summary:
      "It placed third of 31 models and solved all 30 rounds without a format error. " +
      "GPT-6.2 Astra averaged 14.57 questions, and GPT-6 Astra averaged 13.67. " +
      "One round was retried after the answering model returned an invalid response.",
    link: {
      type: "model",
      editionId: "1.1",
      modelId: "M-0046",
    },
  },
  {
    date: "2026-12-05",
    displayDate: "5 December 2026",
    title: "Amazon Ergo (high) averages 19.13 questions in edition 1.1.",
    summary:
      "Ergo placed 21st of 30 models and solved 27 of 30 rounds. " +
      "Kimi K3.1 Pro averaged 15.90 questions and solved all 30. " +
      "On Door handle, Ergo averaged 23.00 questions and Kimi averaged 25.00.",
    link: {
      type: "model",
      editionId: "1.1",
      modelId: "M-0045",
    },
  },
  {
    date: "2026-12-02",
    displayDate: "2 December 2026",
    title: "Kimi K3.1 Pro (high) averages 15.90 questions in edition 1.1.",
    summary:
      "Kimi placed 11th of 29 models and solved all 30 rounds without a format error. " +
      "DeepSeek V4.1 Flash 1017 averaged 22.70 questions in the same edition. " +
      "Kimi solved the three Door handle rounds in 22, 27 and 26 questions. DeepSeek solved one of the three. " +
      "Nine Kimi rounds were retried after the provider rate-limited their first attempts.",
    link: {
      type: "model",
      editionId: "1.1",
      modelId: "M-0044",
    },
  },
  {
    date: "2026-11-21",
    displayDate: "21 November 2026",
    title: "GPT-6.2 Astra (high) averages 14.57 questions in its first Deep20Bench run.",
    summary:
      "GPT-6.2 Astra placed fifth of 28 models in edition 1.1 and solved all 30 rounds without a format error. " +
      "It matched Claude Fable 5.2’s question score. Fable placed fourth because its average had less uncertainty. " +
      "GPT-6 Astra averaged 13.67 questions. On Door handle, GPT-6.2 Astra averaged 23.67 questions, " +
      "up from 17.67 for GPT-6 Astra. On Eyebrow, it averaged 10.67, down from 12.67.",
    link: {
      type: "model",
      editionId: "1.1",
      modelId: "M-0043",
    },
  },
  {
    date: "2026-11-20",
    displayDate: "20 November 2026",
    title: "Gemini 4 Neon (high) averages 13.90 questions in its first Deep20Bench run.",
    summary:
      "Gemini 4 Neon placed third of 27 models in edition 1.1. GPT-6 Astra and Gemini 4 Argon both averaged 13.67 questions. " +
      "Neon solved all 30 rounds without a format error. " +
      "It averaged 10.00 questions on Garfield, compared with 12.00 for Argon. " +
      "Bike pump was Neon's hardest subject at 27.00 questions, compared with Argon's 22.67.",
    link: {
      type: "model",
      editionId: "1.1",
      modelId: "M-0042",
    },
  },
  {
    date: "2026-11-18",
    displayDate: "18 November 2026",
    title: "GPT-6.2 Sol (high) averages 14.67 questions in its first Deep20Bench run.",
    summary:
      "GPT-6.2 Sol placed fourth of 26 models in edition 1.1. GPT-6.1 Sol averaged 15.23 questions. " +
      "The new model solved all 30 rounds without a format error. " +
      "It averaged 17.33 questions on Door handle, down from 33.33 for GPT-6.1 Sol. " +
      "Bike pump took 29.67 questions, up from 20.67.",
    link: {
      type: "model",
      editionId: "1.1",
      modelId: "M-0041",
    },
  },
  {
    date: "2026-11-13",
    displayDate: "13 November 2026",
    title: "Gemini 4 Hydrogen averages 14.93 questions in its first Deep20Bench run.",
    summary:
      "At high reasoning, Gemini 4 Hydrogen placed fifth of 25 models in edition 1.1. " +
      "It solved all 30 rounds without a format error. Gemini 4 Argon averaged 13.67 questions. " +
      "Hydrogen needed fewer questions on Moon (10.00 versus 12.33) and more on Door handle " +
      "(25.67 versus 16.00), its largest gap with Argon. Bike pump was Hydrogen’s hardest subject " +
      "at 29.33 questions. Two Bike pump rounds were replayed after the answering model’s replies failed validation.",
    link: {
      type: "model",
      editionId: "1.1",
      modelId: "M-0040",
    },
  },
  {
    date: "2026-11-09",
    displayDate: "9 November 2026",
    title: "Claude Fable 5.2 (high) joins the leaderboard.",
    summary:
      "It averaged 14.57 questions per round in edition 1.1, third of 24 models, " +
      "and solved all 30 rounds with no format errors. GPT-6 Astra and Gemini 4 Argon both scored 13.67. " +
      "Bike pump was its hardest subject at 33.33 questions per round. " +
      "The tested model cost $3.29 over 30 rounds, excluding answer checks and the earlier attempt of one round retried after a technical failure.",
    link: {
      type: "model",
      editionId: "1.1",
      modelId: "M-0038",
    },
  },
  {
    date: "2026-10-29",
    displayDate: "29 October 2026",
    title: "DeepSeek V4.1 Flash 1017 (high) joins the leaderboard.",
    summary:
      "It finished edition 1.1 with a question score of 22.70, 21st of 23 models, " +
      "solving 25 of 30 rounds. Five rounds failed and five format errors were recorded. " +
      "gpt-oss 120B (high) scored 22.23. DeepSeek scored 9.33 on Albert Einstein, " +
      "slightly below leader GPT-6 Astra’s 9.67, but 40.00 on Bike pump against 26.33. " +
      "Eyebrow and Door handle accounted for four of its five failed rounds. " +
      "The tested model cost $0.30 over 30 rounds, excluding answer checks.",
    link: {
      type: "model",
      editionId: "1.1",
      modelId: "M-0037",
    },
  },
  {
    date: "2026-10-28",
    displayDate: "28 October 2026",
    title: "GPT-6.1 Terra (high) joins the leaderboard.",
    summary:
      "It averaged 18.83 questions per round in edition 1.1, 14th of 22 models, " +
      "with 3 failed rounds out of 30 and no format errors. GPT-6.1 Sol (high) averaged 15.23. " +
      "Terra needed fewer questions on Door handle (28.00 against 33.33), " +
      "but more on Albert Schweitzer (39.33 against 19.33), where two rounds failed. " +
      "The tested model cost $0.57 over 30 rounds, compared with Sol’s $1.13. " +
      "These costs exclude answer checks and the earlier attempts of rounds repeated after technical failures.",
    link: {
      type: "model",
      editionId: "1.1",
      modelId: "M-0036",
    },
  },
  {
    date: "2026-10-23",
    displayDate: "23 October 2026",
    title: "Claude Haiku 5.5 (high) joins the leaderboard.",
    summary:
      "It averaged 20.00 questions per round in edition 1.1, 15th of 21 models, with 5 failed rounds out of 30. " +
      "Compared with GPT-6 Luna (high) at 21.17, it needed fewer questions on seven of the ten subjects, " +
      "with clear leads on Garfield and Achilles. Spider web was its weak spot: 30, 38, and 21 questions, " +
      "against Luna’s 16, 22, and 15.",
    link: {
      type: "model",
      editionId: "1.1",
      modelId: "M-0035",
    },
  },
  {
    date: "2026-10-14",
    displayDate: "14 October 2026",
    title: "Gemini 4 Argon (high) matches the lowest average score.",
    summary:
      "It averaged 13.67 questions per round in edition 1.1, the same as GPT-6 Astra (high): both used 410 questions over 30 rounds and solved every round. " +
      "Astra ranks first because its 95% confidence interval is narrower. " +
      "Argon was the best of 20 models on Door handle and second on Albert Schweitzer and Bike pump, " +
      "but 19th on Moon, which took it 11, 12, and 14 questions.",
    link: {
      type: "model",
      editionId: "1.1",
      modelId: "M-0034",
    },
  },
  {
    date: "2026-10-13",
    displayDate: "13 October 2026",
    title: "Muse Wonder (high) joins the leaderboard.",
    summary:
      "It averaged 19.63 questions per round in edition 1.1, 13th of 19 models at the time. " +
      "Some subjects were much harder for it than others: it was 9th best on Albert Schweitzer but 18th on Garfield, " +
      "which took it 10, 22, and 30 questions. Achilles took 8 questions every time.",
    link: {
      type: "model",
      editionId: "1.1",
      modelId: "M-0033",
    },
  },
  {
    date: "2026-09-30",
    displayDate: "30 September 2026",
    title: "Claude Sonnet 5.5 (high) joins the leaderboard.",
    summary:
      "It averaged 17.83 questions per round in edition 1.1, with 3 failed rounds out of 30.",
    link: {
      type: "model",
      editionId: "1.1",
      modelId: "M-0032",
    },
  },
  {
    date: "2026-09-30",
    displayDate: "30 September 2026",
    title: "GPT-6.1 Sol (high) joins the leaderboard.",
    summary:
      "It averaged 15.23 questions per round in edition 1.1, with 1 failed round out of 30.",
    link: {
      type: "model",
      editionId: "1.1",
      modelId: "M-0031",
    },
  },
  {
    date: "2026-09-27",
    displayDate: "27 September 2026",
    title: "Claude Opus 5.5 (high) joins the leaderboard.",
    summary:
      "It averaged 15.00 questions per round in edition 1.1, with 1 failed round out of 30.",
    link: {
      type: "model",
      editionId: "1.1",
      modelId: "M-0030",
    },
  },
  {
    date: "2026-09-27",
    displayDate: "27 September 2026",
    title: "GPT-6 Sol (high) joins the leaderboard.",
    summary:
      "It averaged 18.03 questions per round in edition 1.1, with no failed rounds.",
    link: {
      type: "model",
      editionId: "1.1",
      modelId: "M-0029",
    },
  },
  {
    date: "2026-09-27",
    displayDate: "27 September 2026",
    title: "GPT-6 Luna (high) joins the leaderboard.",
    summary:
      "It averaged 21.17 questions per round in edition 1.1, with 6 failed rounds out of 30.",
    link: {
      type: "model",
      editionId: "1.1",
      modelId: "M-0028",
    },
  },
  {
    date: "2026-09-27",
    displayDate: "27 September 2026",
    title: "Grok 4.7 (high) joins the leaderboard.",
    summary:
      "It averaged 22.23 questions per round in edition 1.1, with 8 failed rounds out of 30.",
    link: {
      type: "model",
      editionId: "1.1",
      modelId: "M-0027",
    },
  },
  {
    date: "2026-09-05",
    displayDate: "5 September 2026",
    title: "GPT-6 Astra (high) joins the leaderboard.",
    summary: "It averaged 15.09 questions per round in edition 1.0, with 2 failed rounds out of 35.",
    link: {
      type: "model",
      editionId: "1.0",
      modelId: "M-0022",
    },
  },
  {
    date: "2026-09-04",
    displayDate: "4 September 2026",
    title: "Gemini 3.8 Flash (high) joins the leaderboard.",
    summary: "It averaged 13.14 questions per round in edition 1.0, with no failed rounds.",
    link: {
      type: "model",
      editionId: "1.0",
      modelId: "M-0021",
    },
  },
  {
    date: "2026-09-02",
    displayDate: "2 September 2026",
    title: "Claude Fable 5.1 (high) joins the leaderboard.",
    summary: "It averaged 12.11 questions per round in edition 1.0, with 1 failed round out of 35.",
    link: {
      type: "model",
      editionId: "1.0",
      modelId: "M-0020",
    },
  },
  {
    date: "2026-08-30",
    displayDate: "30 August 2026",
    title: "Behind Deep20Bench: the hard part wasn’t the game.",
    summary:
      "Patrick writes about what it took to build Deep20Bench: wrong answers from the answering model, the blind second check, format errors, and the design choices along the way.",
    link: {
      type: "external",
      href: "https://medium.com/@patrick.heusser/i-built-an-llm-benchmark-around-twenty-questions-the-hard-part-wasnt-the-game-e743c0683da8",
      label: "Read article",
    },
  },
  {
    date: "2026-08-23",
    displayDate: "23 August 2026",
    title: "We tried Ox Alpha (high) from OpenRouter.",
    summary:
      "An anonymous stealth model on OpenRouter. It averaged 17.60 questions per round in edition 1.0, 12th of 15 models at the time.",
    link: {
      type: "model",
      editionId: "1.0",
      modelId: "M-0017",
    },
  },
  {
    date: "2026-08-17",
    displayDate: "17 August 2026",
    title: "Gemini 3.7 Flash (high) joins the leaderboard.",
    summary: "It averaged 14.03 questions per round in edition 1.0, with 1 failed round out of 35.",
    link: {
      type: "model",
      editionId: "1.0",
      modelId: "M-0016",
    },
  },
  {
    date: "2026-08-15",
    displayDate: "15 August 2026",
    title: "Grok 4.6 (high) joins the leaderboard.",
    summary: "It averaged 14.29 questions per round in edition 1.0, with no failed rounds.",
    link: {
      type: "model",
      editionId: "1.0",
      modelId: "M-0015",
    },
  },
  {
    date: "2026-08-05",
    displayDate: "5 August 2026",
    title: "Claude Fable 5 (high) joins the leaderboard.",
    summary: "It averaged 12.06 questions per round in edition 1.0, with no failed rounds.",
    link: {
      type: "model",
      editionId: "1.0",
      modelId: "M-0014",
    },
  },
] as const;

// Some published reports appear before the model joins the leaderboard.
const newsModelRoute = (modelId: string, editionId: string) => {
  const slug = modelSlug(modelId, editionId);
  if (slug !== null) return modelRoute(slug, editionId);
  const run = editionsIndex.value?.editions.find(edition => edition.edition_id === editionId)
    ?.runs.find(item => item.model_id === modelId && item.classification === "official");
  return run ? runRoute(run.execution_id) : editionRoute("results", { editionId });
};

const newsBatchSize = 4;
const orderedNewsEntries = [...newsEntries].sort((a, b) => b.date.localeCompare(a.date));
const newsGroups = [
  orderedNewsEntries.slice(0, newsBatchSize),
  orderedNewsEntries.slice(newsBatchSize),
].filter((group) => group.length > 0);
const enhancedNews = ref(false);
const visibleNewsCount = ref(Math.min(newsBatchSize, newsEntries.length));
const nextNewsCount = computed(() =>
  Math.min(newsBatchSize, newsEntries.length - visibleNewsCount.value),
);
const newsList = ref<HTMLElement | null>(null);
const showOlderButton = ref<HTMLButtonElement | null>(null);

onMounted(() => {
  // Preserve an archive opened before hydration; reuse the same rendered entries.
  if (newsList.value?.querySelector("details[open]")) {
    visibleNewsCount.value = newsEntries.length;
  }
  enhancedNews.value = true;
});

const showOlderNews = async (): Promise<void> => {
  const previousCount = visibleNewsCount.value;
  const previousScroll = window.scrollY;
  visibleNewsCount.value += nextNewsCount.value;
  await nextTick();
  newsList.value?.querySelectorAll<HTMLElement>(".news-entry")[previousCount]?.focus({
    preventScroll: true,
  });
  window.scrollTo({ top: previousScroll, behavior: "instant" });
};

const showLatestNews = async (): Promise<void> => {
  visibleNewsCount.value = Math.min(newsBatchSize, newsEntries.length);
  await nextTick();
  showOlderButton.value?.focus({ preventScroll: true });
  showOlderButton.value?.scrollIntoView({ block: "nearest", behavior: "instant" });
};

const priorWork = [
  {
    year: "2018",
    kind: "Question strategy",
    title: "Learning-to-Ask: Knowledge Acquisition via 20 Questions",
    authors: "Yihong Chen et al. · KDD",
    description: "Learns which questions to ask to identify a subject and gather knowledge.",
    href: "https://www.microsoft.com/en-us/research/publication/learning-to-ask-knowledge-acquisition-via-20-questions/",
    source: "Microsoft Research",
  },
  {
    year: "2022",
    kind: "World knowledge",
    title: "20Q: Overlap-Free World Knowledge Benchmark for Language Models",
    authors: "Maxime De Bruyn et al. · GEM",
    description: "Uses Twenty Questions to test world knowledge with separate training and test subjects.",
    href: "https://aclanthology.org/2022.gem-1.46/",
    source: "ACL Anthology",
  },
  {
    year: "2024",
    kind: "Planning benchmark",
    title: "The Entity-Deduction Arena",
    authors: "Yizhe Zhang, Jiarui Lu & Navdeep Jaitly · Apple · ACL",
    description: "Tests how language models plan questions and use earlier answers to find a hidden subject.",
    href: "https://machinelearning.apple.com/research/parlor-game-arena",
    source: "Apple Machine Learning Research",
  },
  {
    year: "2025",
    kind: "Choosing useful questions",
    title: "Adaptive Elicitation of Latent Information Using Natural Language",
    authors: "Jimmy Wang et al. · ICML",
    description: "Chooses the questions that most reduce uncertainty about the answer.",
    href: "https://openreview.net/forum?id=I7N6vtUChM",
    source: "OpenReview",
  },
  {
    year: "2025",
    kind: "Information gain",
    title: "BED-LLM: Intelligent Information Gathering with LLMs",
    authors: "Deepro Choudhury et al. · Apple · ICLR",
    description: "Chooses questions by how much information each answer is expected to give.",
    href: "https://machinelearning.apple.com/research/bed-llm",
    source: "Apple Machine Learning Research",
  },
] as const;

const applyRouteContext = (): void => {
  setRouteContext({
    title: "About",
    description: "The origin of Deep20Bench, project news, and related work.",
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
  <div id="route-content" class="page story-page" tabindex="-1">
    <section class="story-hero site-boundary-shell">
      <div class="story-grid" aria-hidden="true"></div>
      <div class="hero-number" aria-hidden="true">20</div>
      <div class="story-hero-inner site-boundary">
        <div class="hero-copy">
          <p class="eyebrow">Origin · news · prior work</p>
          <h1>A shared idea, built into a benchmark.</h1>
          <p>
            Patrick Heusser and Markus Tuor came up with Deep20Bench while playing Twenty
            Questions with the kids. Patrick then designed and built the benchmark.
          </p>
        </div>
        <nav class="hero-jump section-links" aria-label="About Deep20Bench">
          <a href="#news">Latest news ↓</a>
          <a href="#research">Related research ↓</a>
        </nav>
      </div>
    </section>

    <section id="news" class="content-section news-section" aria-labelledby="news-title">
      <div class="content-inner">
        <header class="section-heading">
          <div>
            <p class="eyebrow">Updates</p>
            <h2 id="news-title">What’s new.</h2>
          </div>
          <p>
            New models, releases, and articles. A score is the average number of questions per
            round, with a fixed penalty for failed rounds. Lower is better.
          </p>
        </header>
        <div id="news-list" ref="newsList" class="news-list">
          <component
            :is="groupIndex === 0 || enhancedNews ? 'div' : 'details'"
            v-for="(group, groupIndex) in newsGroups"
            :key="groupIndex"
            v-show="groupIndex === 0 || !enhancedNews || visibleNewsCount > newsBatchSize"
            class="news-group"
          >
            <summary
              v-if="groupIndex > 0 && !enhancedNews"
              class="button button-secondary news-archive-summary"
            >
              Older updates ({{ group.length }})
            </summary>
            <article
              v-for="(entry, entryIndex) in group"
              :key="`${entry.date}-${entry.title}`"
              v-show="!enhancedNews || groupIndex === 0 || entryIndex < visibleNewsCount - newsBatchSize"
              class="news-entry"
              :class="{ 'news-entry--latest': groupIndex === 0 && entryIndex === 0 }"
              tabindex="-1"
            >
              <time :datetime="entry.date">{{ entry.displayDate }}</time>
              <div>
                <h3>{{ entry.title }}</h3>
                <p>{{ entry.summary }}</p>
              </div>
              <a
                v-if="entry.link.type === 'external'"
                class="news-link"
                :href="entry.link.href"
                target="_blank"
                rel="noreferrer"
                :aria-label="`${entry.link.label} (opens in a new tab)`"
              >
                {{ entry.link.label }} ↗
              </a>
              <RouterLink
                v-else
                class="news-link"
                :to="newsModelRoute(entry.link.modelId, entry.link.editionId)"
              >
                View model results →
              </RouterLink>
            </article>
          </component>
        </div>
        <div v-if="enhancedNews" class="news-controls">
          <p role="status" aria-live="polite" aria-atomic="true">
            Showing {{ visibleNewsCount }} of {{ newsEntries.length }} updates
          </p>
          <div class="news-actions">
            <button
              v-if="nextNewsCount > 0"
              ref="showOlderButton"
              type="button"
              class="button button-secondary"
              aria-controls="news-list"
              @click="showOlderNews"
            >
              Show {{ nextNewsCount }} older {{ nextNewsCount === 1 ? "update" : "updates" }}
            </button>
            <button
              v-if="visibleNewsCount > newsBatchSize"
              type="button"
              class="button button-secondary"
              aria-controls="news-list"
              @click="showLatestNews"
            >
              Show latest only
            </button>
          </div>
        </div>
      </div>
    </section>

    <section id="research" class="content-section research-section" aria-labelledby="research-title">
      <div class="content-inner">
        <header class="section-heading">
          <div>
            <p class="eyebrow">Prior work</p>
            <h2 id="research-title">Related research.</h2>
          </div>
          <p>Deep20Bench was developed independently. These projects work on related problems.</p>
        </header>
        <table class="work-table">
          <caption>
            Research related to Deep20Bench
          </caption>
          <colgroup>
            <col class="work-col-year" />
            <col class="work-col-kind" />
            <col />
            <col class="work-col-source" />
          </colgroup>
          <thead>
            <tr>
              <th scope="col">Year</th>
              <th scope="col">Focus</th>
              <th scope="col">Publication</th>
              <th scope="col">Source</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="work in priorWork"
              :key="work.title"
            >
              <td class="work-year">{{ work.year }}</td>
              <td class="work-kind">{{ work.kind }}</td>
              <td class="work-details">
                <h3>{{ work.title }}</h3>
                <p class="work-authors">{{ work.authors }}</p>
                <p>{{ work.description }}</p>
              </td>
              <td class="work-source">
                <a
                  :href="work.href"
                  target="_blank"
                  rel="noreferrer"
                  :aria-label="`Read ${work.title} (opens in a new tab)`"
                >
                  {{ work.source }} ↗
                </a>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <section class="story-closing site-boundary-shell">
      <div class="story-closing-inner site-boundary">
        <div>
          <p class="eyebrow">Next</p>
          <h2>Method and results.</h2>
        </div>
        <div>
          <p>Read the rules or inspect the current model runs.</p>
          <div class="button-row">
            <RouterLink class="button button-primary" :to="editionRoute('methodology')">
              Method
            </RouterLink>
            <RouterLink class="button button-secondary" :to="editionRoute('results')">
              Results
            </RouterLink>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.story-hero {
  position: relative;
  min-height: clamp(25rem, 48vh, 32rem);
  padding-block: clamp(4rem, 7vw, 6.5rem);
  overflow: hidden;
  background: var(--ink);
  color: white;
}

.story-hero-inner {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  min-height: calc(clamp(25rem, 48vh, 32rem) - 2 * clamp(4rem, 7vw, 6.5rem));
}

.story-grid {
  position: absolute;
  inset: 0;
  opacity: 0.075;
  background-image:
    linear-gradient(rgb(255 255 255 / 20%) 1px, transparent 1px),
    linear-gradient(90deg, rgb(255 255 255 / 20%) 1px, transparent 1px);
  background-size: 88px 88px;
}

.hero-number {
  position: absolute;
  right: max(var(--gutter), calc((100vw - var(--max)) / 2));
  bottom: -0.32em;
  color: rgb(255 255 255 / 4%);
  font-size: clamp(15rem, 42vw, 42rem);
  font-weight: var(--font-weight-extrabold);
  letter-spacing: -0.12em;
}

.hero-copy,
.hero-jump {
  position: relative;
}

.hero-copy {
  align-self: center;
  max-width: 56rem;
}

.hero-copy h1,
.news-section h2,
.story-closing h2 {
  margin: 0;
  font-family: var(--font-display);
  font-size: clamp(3.3rem, 5.5vw, 5.5rem);
  font-weight: var(--font-weight-medium);
  letter-spacing: -0.048em;
  line-height: 0.94;
}

.hero-copy > p:last-child {
  max-width: 44rem;
  color: rgb(255 255 255 / 66%);
  font-size: 0.9rem;
  line-height: 1.65;
}

.hero-jump {
  align-self: end;
  margin-left: 1rem;
  color: var(--acid);
  font-size: var(--text-small);
  font-weight: var(--font-weight-bold);
}

.news-section {
  background: var(--surface-rail);
}

.news-list {
  display: grid;
  gap: 1rem;
}

div.news-group {
  display: grid;
  gap: 1rem;
}

details.news-group > .news-entry {
  margin-top: 1rem;
}

.news-archive-summary {
  width: fit-content;
}

.news-controls,
.news-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.75rem;
}

.news-controls {
  justify-content: space-between;
  margin-top: 1.5rem;
}

.news-controls p {
  margin: 0;
  color: var(--muted);
  font-size: var(--text-small);
}

.news-entry {
  display: grid;
  grid-template-columns: minmax(9rem, 0.25fr) minmax(0, 1fr) auto;
  gap: clamp(1.5rem, 4vw, 4rem);
  align-items: center;
  padding: clamp(1.25rem, 2.5vw, 2rem) clamp(1.5rem, 3vw, 2.5rem);
  border: var(--rule-default);
  background: var(--paper-bright);
}

/* Only the newest update is highlighted, so it stands out from the archive. */
.news-entry--latest {
  padding-block: clamp(1.5rem, 3vw, 2.5rem);
  border: var(--rule-strong);
  background: var(--acid);
}

.news-entry time {
  color: var(--blue-ink);
  font-size: var(--text-micro);
  font-weight: var(--font-weight-bold);
  letter-spacing: 0.06em;
  text-transform: uppercase;
}

.news-entry h3 {
  margin: 0;
  font-family: var(--font-display);
  font-size: clamp(1.35rem, 2.2vw, 1.75rem);
  font-weight: var(--font-weight-medium);
}

.news-entry--latest h3 {
  font-size: clamp(1.65rem, 3vw, 2.4rem);
}

.news-entry p {
  margin: 0.4rem 0 0;
  line-height: 1.55;
}

.story-closing {
  padding-block: clamp(3.8rem, 8vw, 7rem);
  background: var(--ink);
  color: white;
}

.story-closing-inner {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(20rem, 0.65fr);
  column-gap: clamp(3rem, 8vw, 8rem);
  row-gap: 1.25rem;
}

.work-table {
  width: 100%;
  border-top: var(--rule-strong);
  border-collapse: collapse;
  table-layout: fixed;
}

.work-table caption {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}

.work-col-year {
  width: 8rem;
}

.work-col-kind {
  width: 7rem;
}

.work-col-source {
  width: 18rem;
}

.work-table th {
  padding: 0.75rem 1.5rem 0.75rem 0;
  border-bottom: var(--rule-strong);
  color: var(--muted);
  font-size: var(--text-micro);
  font-weight: var(--font-weight-bold);
  letter-spacing: 0.08em;
  text-align: left;
  text-transform: uppercase;
}

.work-table th:last-child,
.work-table td:last-child {
  padding-right: 0;
  text-align: right;
}

.work-table td {
  padding: 1.3rem 1.5rem 1.3rem 0;
  border-bottom: var(--rule-default);
  vertical-align: middle;
}

.work-year {
  color: var(--blue-ink);
  font: var(--font-weight-bold) var(--text-small) var(--font-mono);
}

.work-kind,
.work-authors {
  color: var(--muted);
  font-size: var(--text-small);
}

.work-kind {
  line-height: 1.35;
}

.work-table h3 {
  margin: 0;
  font-family: var(--font-display);
  font-size: 1.5rem;
  font-weight: var(--font-weight-medium);
}

.work-table p {
  margin: 0.35rem 0 0;
  color: var(--muted);
}

.work-source a {
  font-size: var(--text-small);
  font-weight: var(--font-weight-bold);
}

.story-closing h2 {
  max-width: 11ch;
  font-size: clamp(2.7rem, 4vw, 4rem);
}

.story-closing-inner > div:last-child > p {
  color: rgb(255 255 255 / 62%);
}

@media (max-width: 850px) {
  .story-closing-inner {
    grid-template-columns: 1fr;
  }

  .news-entry {
    grid-template-columns: 1fr auto;
  }

  .news-entry > div {
    grid-column: 1 / -1;
    grid-row: 2;
  }

  .work-table {
    display: block;
    border-collapse: separate;
    table-layout: auto;
  }

  .work-table colgroup,
  .work-table thead {
    display: none;
  }

  .work-table tbody {
    display: block;
  }

  .work-table tr {
    display: grid;
    grid-template-columns: auto 1fr;
    column-gap: 1.25rem;
    padding: 1.3rem 0;
    border-bottom: var(--rule-default);
  }

  .work-table td {
    display: block;
    padding: 0;
    border: 0;
  }

  .work-year {
    grid-row: 1 / 4;
  }

  .work-kind,
  .work-details,
  .work-source {
    grid-column: 2;
  }

  .work-details {
    margin-top: 0.7rem;
  }

  .work-table td:last-child {
    margin-top: 0.75rem;
    text-align: left;
  }
}

@media (max-width: 560px) {
  .story-hero-inner {
    grid-template-columns: 1fr;
  }

  .story-hero { padding-block: 2rem; min-height: 0; }
  .story-hero-inner { min-height: 0; }
  .hero-jump { margin: 1rem 0 0; }

  .news-entry {
    grid-template-columns: 1fr;
  }

  .news-entry > div,
  .news-link {
    grid-column: 1;
  }
}
</style>
