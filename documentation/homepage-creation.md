# Homepage creation and publication

Status: implemented publication for benchmark editions 1 and 1.1, with separate
latest-qualified-run selection and 1.1 as the GUI default.

## Dated benchmark results

Publish each qualifying date as a separate run with its own score and report. Rank the latest qualifying run per model; never average different dates. Results can show all dated runs, and Compare selects exact executions, including several dates of the same model. Shared comparison URLs pin those executions. Earlier reports remain crawlable, canonical and in the sitemap. Historical runs do not inherit current ranks or normalized efficiency values. See the publication README for the dated-run data contract.

All dated runs overlays earlier dates as hollow markers while the latest run keeps the solid marker or bar and determines the model order. Hover and keyboard focus reveal dates and connect a model's observations; overlapping markers offer an explicit date choice. The accessible date list includes each recorded value and a difference defined as earlier minus latest. Efficiency history uses actual cost and score on shared axes, separate from the current normalized ranking.

## Purpose

Deep20Bench publishes a static GitHub Pages website derived from completed benchmark
artifacts. The site provides an approachable leaderboard and an
evidence-first research explorer. It must show a clearly defined winner without hiding success
rates, subject-level variation, costs, provenance, or experimental results.

The website is a post-processing product. It never participates in a benchmark execution and
must not become a source of Guesser context, session state, cache state, or retry input.

Public copy uses plain, concise language without marketing tone. Name the actual group:
subjects, compared models, or edition rules, rather than "cohort". Prefer "answer checks",
"run details", and "rounds" to "adjudication", "provenance", and "episodes". Use "round" for one
game in all visible text and labels, including headings such as "Round 2"; data field names,
IDs, and URLs keep `trial` and `episode`. Say "format errors" or "valid format" rather than
"output contract" or "contract compliance". Define precise technical terms such as confidence
intervals where readers encounter them. Keep published field names, research titles, license
terms, recorded game text, and model-visible instructions unchanged by copy edits.

The durable benchmark artifacts remain the source evidence. Generated website data and HTML are
reproducible projections of that evidence, not a second benchmark result store.

## Edition extension

The edition-specific contract in [publication README](../source/publication/README.md#edition-contracts)
defines qualification and public schemas. Edition 1 retains seven subjects, five rounds,
and a 50-question limit; edition 1.1 declares ten subjects, three rounds, a 40-question limit,
and four directional question answers plus UNKNOWN. Rankings and downloads are independent.
Both use the existing compiler and Vue components. Every data loader and detail document
carries edition identity. Schema v10 supports qualified transcripts; the v9 URL and schema
remain maintained for edition 1.

The persistent edition selector is a compact dropdown showing the selected version and its
Current or Previous status. A native details disclosure contains ordinary edition links,
the selected edition's subject/round/question settings, answer vocabulary, and What changed
link. The panel works without JavaScript and uses the same controls on desktop and mobile.
With JavaScript, mouse hover or keyboard focus on an edition previews its settings below.
The active edition and checkmark change only after navigation. Moving into the settings keeps
the preview; leaving or closing the panel restores the active edition's settings.
Escape returns focus to the trigger; outside clicks and navigation close the panel after
hydration. Controls have 44-pixel touch targets, and the panel fits narrow screens with its
own scroll area on short viewports. The settings no longer occupy separate page-wide rows.
All six result views share one header component and CSS, without subtitles or per-view
layout overrides. Titles use the same font size as the result tabs, with a small edition
badge. Titles and result tabs share one row on desktop and tablets, without wrapping.
Phones omit the visible title instead of adding another row; the page heading stays available to screen
readers, and the result tabs remain visible below the site header.
The score view, "Twenty Questions LLM leaderboard", summarizes the leading question score
and explains a tie when the confidence interval decides first place. A compact summary
precedes the ranked table or mobile cards. Reports for models outside the leaderboard
have ordinary links under "Other dated runs". The score chart follows the rankings.
The subject table below the chart compares the latest ranked runs in the selected edition.
It shows average scores with penalties, counts of solved rounds and a link to an example
with the fewest counted questions among solved rounds. Switching to all dates keeps the
same subject comparison. A link beside the ranking rules jumps directly to this table.
The first screen shows model results on desktop and phones. Scores, confidence intervals,
sorting, and model links keep their existing meaning.
The selector shares the dark header row on desktop, tablets, and phones. Phones show the
version and status indicator; the full status remains in the accessible name and dropdown.
Narrow phones use an icon-only Menu control. Header controls keep their touch targets,
and the dropdown stays within the viewport.
Previous editions keep a small amber indicator in the selector and a compact, muted notice
below the header. The notice identifies the previous edition and uses plain text links to
the latest edition and the methodology comparison. It uses the
same destination rules as the selector, works without JavaScript, and stays visible until the
current edition finishes loading. A polite live region announces the change without a dialog.
Unversioned pages resolve to 1.1; canonical pages live below `/editions/<id>/`. Existing run
URLs resolve their owner from the edition index. Switching a detail page preserves model and
subject where available, with an explanation when a counterpart is missing. New editions with
no qualifying results show their declared settings and an explicit empty state. Method and
Data pages identify their edition and explain what changed. About has edition-scoped paths
with shared content and canonical `/about/`, so it preserves the selected edition. While an
edition loads, the selector continues to identify the displayed data and shows a loading label.
No cross-edition ranking is shown.

The Compare result tab opens a 1-5 dated-run comparison. A "Compare this run" link on each model
summary opens the same page with that exact run selected. Multiple dates of one model are allowed. One compiler-produced comparison bundle
per edition supplies main metrics, existing subject averages, and expandable round summaries.
The picker shows chosen runs as disabled entries marked selected, rejects duplicate execution IDs,
and makes removed runs available again.
The browser selects columns, compares exact decimals, highlights best/worst values with cell
colors, and calculates descriptive differences. No comparison permutations are generated.
Scored rounds use their published penalty on failure; full round cost and elapsed duration
are labelled separately from tested-model costs and response time. Transcripts load on demand.

URLs preserve ordered execution IDs, a reference execution, metric, subject order, and expanded subjects.
They pin exact execution IDs and expose their completion dates. Legacy model-only links resolve to the latest published runs once.
Share opens the device's native share sheet when available on HTTPS. Otherwise it opens a
link panel with Copy and Close controls. Share toggles the panel; Escape closes it and returns
focus to Share. Copy uses the Clipboard API, then selected-text copying for HTTP previews,
and leaves the link selected for manual copying if both are blocked. Native cancellation
closes quietly; other native sharing failures open the link panel.
Edition switching keeps available model IDs and uses that edition's subject and round counts.
Tables grow with the page. Narrow tables fit two model columns beside sticky row labels;
additional models scroll horizontally. Narrow model headers stack brand, model/version, and
reasoning effort, with redundant provider names hidden. Wider headers retain the inline name.
Model headers reserve the tallest name's text height so reasoning labels and run controls
stay aligned. The reserved space updates with column widths, loaded fonts, and model selection;
removing a long name releases the extra space. Wrapped model names are centered in narrow columns.
Swipe guidance appears only when the table overflows. Model selection and subject expansion
have keyboard access and 44-pixel touch targets. See
the [comparison data contract](../source/publication/README.md#selected-model-comparison).
Comparison highlights and subject/round outcomes retain screen-reader descriptions without visible labels.
Subject rows have one blue disclosure control beside the name. Its brief rotation respects
reduced-motion preferences. Names stay dark while hover and keyboard focus shade the full
subject row, including its label column. Clicking the name or any colored
average expands or collapses the same subject, with one keyboard stop per subject. Averages
never navigate away. After expansion, Open subject links appear at the left of each average
cell, beside its bold value. The inset rounds below use regular-weight values and labeled
Open round links. Narrow cells shorten the visible links to Subject and Round while preserving
their full accessible labels. Navigation actions are absent from collapsed subjects and stay in the same
tab. Round cells highlight fully on hover and keyboard focus. Counted questions appear only
when they differ from the scored value.
This follows the progressive disclosure pattern in
[Carbon's expandable tables](https://www.carbondesignsystem.com/building-blocks/core/components/data-table/guidelines)
and uses the [WAI disclosure button semantics](https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/).
Main metric rows show concise labels. A shared direction guide identifies the higher-is-better
exception, and About metrics contains the longer definitions instead of repeating them in each row.
Main costs, question score, and stability use two decimal places. Subject and round costs
retain four decimal places. Exact published values still determine highlights and differences.
Opening a model, subject, or round from Compare keeps a validated local return URL. The detail
header shows Back to comparison on desktop and mobile, including after navigating between
details or reloading. Returning preserves the view settings and restores page and table scroll
positions during the session, including after refreshing a detail page. Positions use bounded
session storage for the current browser tab, with an in-memory fallback when storage is unavailable.
Compact model headers stay visible while reading each table and track horizontal scrolling.
Solved-rate differences use percentage points (pp); the rates themselves remain percentages.

The Method page starts with "How Deep20Bench works" and a small selected-edition label.
Five sections explain the game, answer checks, scoring, comparisons, and how to inspect results.
The main text defines every available answer, describes answer reuse, and states the limits
of the comparison. Native details sections hold edge cases, checking permissions, formulas,
subject selection, and publication requirements. Existing fragments such as `#answer-reuse`,
`#reliability`, `#subject-design`, and `#eligibility` still reveal their related detail.
The build story is a small link after the main explanation. Edition history comes last in a
native details section labelled "What changed between editions?", closed by default.
The existing `#editions` target is inside the disclosure, so direct links reveal it without
JavaScript. Client navigation opens its containing disclosure before scrolling to the target.

The comparison explains why 1.1 adds Rather yes and Rather no: preserve a direction
supported by partial evidence without presenting it as settled. It distinguishes this intended
benefit from a demonstrated improvement. Changes to subjects, repetitions, limits, and prompts
prevent a cross-edition score difference from isolating the effect of the new answer classes.
See [the five-answer rationale](five-answer-experiment.md#why-add-qualified-answers).

## Dedicated package boundary

Homepage preparation must be owned by a dedicated, independently testable package rather than
being added to the benchmark runner or reporting module.

The package is:

```text
source/publication/
├── compiler/
│   ├── pyproject.toml
│   ├── src/deep20_publication/
│   └── tests/
└── site/
    ├── package.json
    ├── vite.config.ts
    └── src/

config/publication.yml
```

`deep20-publication` is a Python package and command-line composition root. Python is preferred
for the source compiler because the benchmark artifacts already use strict Pydantic models,
YAML envelopes, integrity hashes, and `Decimal` metrics. The package owns:

- Discovery and validation of publishable summary artifacts.
- Integrity verification and schema-version handling.
- Official-cohort matching and newest-qualified-run selection.
- Curated official leaderboard scoring.
- Construction of a strict, versioned public dataset.
- Deterministic JSON and CSV serialization.
- Invocation of the separately packaged static-site build.

The package does not depend on or import benchmark execution, game, Oracle, provider,
credential, prompt, or session implementations. Shared publication-facing artifact contracts
may later move into a small dependency-neutral contracts package used by both the benchmark
producer and publication consumer:

```text
deep20-benchmark ──────► deep20-artifact-contracts
deep20-publication ────► deep20-artifact-contracts
deep20-site ───────────► generated public JSON only
```

This avoids making `deep20-publication` transitively depend on OpenRouter or other live
execution code. The contracts package contains only strict frozen types, identifiers,
publication summary schemas, canonical serialization, and integrity-verification primitives.
It contains no filesystem policy or provider behavior.

The publication core operates only on typed source objects and returns typed dataset objects.
Filesystem discovery and output paths belong to the publication CLI composition root, while
output persistence is represented by an injected typed sink. This preserves the project rule
that reusable libraries do not select paths or open artifacts themselves.

The frontend is a second explicit package nested under the publication boundary:

```text
source/publication/site/
├── package.json
├── vite.config.ts
└── src/
```

It uses Vue, TypeScript, Vite, and Apache ECharts. It does not parse benchmark YAML, reproduce
Python scoring, or decide whether a run is official. It renders only the versioned public JSON
contract produced by `deep20-publication`.

## One-way publication pipeline

```mermaid
flowchart LR
    A["Completed signed<br/>summary + episode artifacts"] --> B["deep20-publication<br/>validate and compile"]
    C["Typed publication<br/>cohort configuration"] --> B
    B --> D["Versioned public<br/>JSON and CSV"]
    D --> E["Vue and Vite<br/>static build"]
    F["Handwritten Vue editorial views"] --> E
    E --> G["Generated committed<br/>docs/ directory"]
    G --> H["GitHub Pages"]
```

The local command is:

```bash
uv run --project source/publication/compiler deep20-publication build
```

It requires no `OPENROUTER_API_KEY` or file under `private/`. Once dependencies are installed,
the build needs no network access. If Node dependencies are missing, the CLI runs `npm ci`.
It never starts model calls or missing benchmarks. Running a paid benchmark and generating
finished publication artifacts remain separate explicit commands.

`--repository` selects the repository root; otherwise it is discovered from the working
directory. Eligibility and model selection come from `config/publication.yml`. The CLI has
no per-run exclusion option, and malformed discovered artifacts fail the build.

An additional verification mode rebuilds into a temporary directory and checks the committed
site without replacing it:

```bash
uv run --project source/publication/compiler deep20-publication build --check
```

## Source artifact contract

The current single-model summary is validated as the signed schema-version-3 contract emitted
by the benchmark. The publication package owns a strict frozen read model for that exact
contract and rejects other shapes or versions. It does not carry a heuristic legacy adapter.
If the benchmark summary changes meaning, it must advance the schema version before the
publisher adds a new explicit reader.

The compact summary must be self-contained for publication and include:

- Execution, benchmark, model, and subject identifiers.
- Model display metadata and immutable configuration hash.
- Benchmark definition and selected-subject catalog hashes.
- Base seed, iterations, question limit, and policy version.
- Start and completion timestamps.
- Source Git commit.
- Complete/publication/infrastructure outcome flags.
- Aggregate counts and distributions.
- Subject aggregates and concise typed trial outcomes.
- References and integrity hashes for adjacent public artifacts.

The publication compiler validates the signed envelope before using any values. It fails on
tampering, duplicate identities, inconsistent counts, missing required provenance, unsafe
paths, or an unsupported schema. It never derives comparison eligibility from filenames,
filesystem timestamps, or display names.

For every completed trial, the publisher follows the summary's typed `trial_result` reference
and validates both the referenced file hash and the signed episode envelope. The episode read
model is also strict and versioned. It supplies the subject context, typed `ASK` and `GUESS`
actions, final adjudicated answer tokens, model-reported Oracle evidence, final Validator
adjudication, resolved component versions, and aggregate cost/token/cache/latency telemetry.
An episode identity must match its compact trial identity before it enters the public
projection.

The active publisher accepts protocol 9. Its read model validates Reviewer and Judge decision
bases while the public projection continues to treat the final quality-controlled token as
authoritative and label the research Oracle's excerpts as model-reported. Blind Reviewer and
Judge decisions remain outside the public episode projection.

The source reader also validates a retained episode's optional sanitized `audit.calls` log.
That validation includes the typed Oracle question class, primary and optional recovery
outcomes, resolution, and bounded model-reported queries. This private forensic projection is
not copied into public JSON. Public technical telemetry is still reconstructed from the
aggregate allowlist, so call IDs, prompt hashes, research queries, recovery detail, router
stages, and other per-call facts remain outside publication.

## Automatic discovery and explicit cohorts

Runs are auto-discovered from the canonical run hierarchy. There is no hand-maintained list of
published execution IDs.

Auto-discovery does not decide which run happens to become the homepage. A typed publication
configuration defines one leaderboard cohort per edition. It fixes:

- Cohort ID and display name.
- Selected subject set and required iteration count.
- Question limit shared by every compared run.
- Score policy version.
- Included model IDs.
- Edition identity, current/previous status, and explicit eligibility requirements.

The registry's `default_edition_id` selects the default GUI edition. All selection, ranking,
uncertainty, and normalization operate separately within each cohort.

A run enters an official cohort only when it:

- Passes all integrity checks.
- Is terminal.
- Uses the active cohort's question limit.
- Contains exactly the active subject set.
- Contains every required completed trial number exactly once for each subject.

A completed model-attributable failure is a completed scored trial. An infrastructure-failed or
missing trial is not; an explicitly requested resume or repair must complete the schedule
before it can qualify. Publication never launches a retry. There is no
four-of-five fallback or trial sampling. A different question limit produces
`question_limit_mismatch`: 40-question runs cannot enter the historical 50-question cohort, or
vice versa. Historical edition 1 qualification deliberately does not compare
benchmark version, seed, subject-catalog hash, publication-eligibility flags, or
model configuration against current catalog values. Model metadata is projected from the
selected signed run.

Edition 1.1 additionally pins the paired qualified profiles, base seed, subject identity
hashes, game rules, support-model configuration hashes, the Oracle factual-contract hash, and
every role's prompt revision. The 8 September 2026 release decision accepts the current concise
evidence/knowledge policy and three recorded revisions covering Gemini 3.8 Flash,
GPT-6 Astra, and the completed Claude Opus repair. Each revision pins a complete contract
and any observed role-version
combinations; a run cannot mix pins from different contracts. The Method page states that
adjudication and subject-description revisions can affect comparisons. Later execution changes
do not silently change this definition. See the publication README for the full contract.

If several official executions are complete for the same model, the leaderboard uses the one
with the greatest typed `completed_at` value. It never chooses the best-scoring execution. Only
that selected execution is published for the model. Older complete executions and valid
non-qualifying runs remain in the durable source archive but are omitted from the public
projection. Models without a complete run are omitted from the result set. A timestamp tie is
an error rather than an implicit filename-based choice, and invalid or tampered discovered
artifacts fail the build.

## Winner and scoring rule

The homepage winner is the model ranked first in the active official cohort: lowest question
score, then narrowest 95% confidence interval when exact scores match.
The headline number stays in the same unit as the game: questions. Lower is better.

For a benchmark with question limit `Q`:

```text
failure penalty = Q + 1
trial value = counted questions when successful, otherwise failure penalty
subject value = average of all trial values for that subject
model score = average of all subject averages
```

This calculation:

- Uses exact `Decimal` arithmetic.
- Gives every subject equal weight.
- Gives every completed trial equal weight within its subject.
- Ensures every failed trial affects the score.
- Treats protocol failures and early Validator `UNKNOWN` results as failures rather than
  artificially cheap trials.
- Keeps equal unrounded scores equal.

Every page displays average question scores to two decimal places (single rounds as whole
questions) and ranks on the exact unrounded
value, then the exact 95% confidence-interval width (upper bound minus lower bound). A narrower
interval ranks first when scores match. Equal scores and widths share a competition rank; the
next rank skips the tied positions. An unavailable interval follows available intervals within
the same score group. This is a ranking rule, not a pairwise significance test. The homepage,
results, and Method page explain it. Subtle circled rank numbers appear on winner links, result
tables, mobile cards, and run summaries; shared ranks use `=1`, `=2`, and so on. Ranking notes
appear beside the chart only when scores match; chart help and the Method page always explain
the rule. The badges remain plain text with accessible rank labels. Detailed run and
subject views show the model score and subject averages. Episode views
show both counted questions and penalized questions. A model failure shows both its observed
count and the declared penalty so 51 is never mistaken for an observed question count.

Every score presentation states that lower is better. Model failures and unavailable
infrastructure results also have explicit text states. Text, position on a linear scale, and
texture repeat the meaning so color is never the only cue. The score explanation uses a
focusable disclosure that works by click, keyboard, or tap; mobile does not depend on hover.

The winner never appears without adjacent success rate, trial and subject counts, and a link to
the scoring explanation. Cost is a separate comparison and may support a separate “best value”
label; it is not a hidden tie-breaker. Recorded historical cost and dated catalog pricing must
remain distinguishable.

The publication shows a stratified 95% repeated-trial confidence interval beside every official model
score. It estimates trial variation separately within each fixed subject, then combines those
equally weighted variance estimates with a Welch–Satterthwaite t interval. A larger interval
width indicates less repeatable performance on the current subjects. It does not estimate uncertainty
from subject selection, model or provider changes, or future benchmark versions. Individual
model intervals are not pairwise significance tests. The publication also retains subject
averages and individual trial values; it does not remove outliers or create a cohort-relative
composite score. For runs with historical answer reuse, this interpretation is conditional
on the recorded cache policy and inventory; the calculation has no covariance correction for
shared adjudicated answers. See [confidence intervals](confidence-intervals.md).

The dedicated Stability result view orders models by the width of that 95% interval. Every
model uses the same confidence level, so the level itself is not a ranking measure. Smaller
interval widths rank first. Question score remains visible as context but does not affect the stability
rank, allowing a model to be consistently bad or inconsistently good. A two-dimensional scatter
chart places CI width against question score. Lower-left means lower score and a smaller
confidence interval width; it does not define a combined rank.

## Public website

The site is a focused Vue publication with build-time static rendering and hydration:

- Homepage with question-score winner, leaderboard, methodology summary, and limitations.
- A dedicated Story & prior work page that records the benchmark's human origin, credits its
  makers, and links directly to the research lineage it belongs to.
- Explorer with score comparison, subject-by-model heatmap, raw trial spread, and cost
  trade-offs.
- Selected-model metadata with the current official result and per-subject results.
- One stable summary page per model and edition at `/editions/<id>/models/<slug>/`, plus a
  model list. It keeps its address when a newer run replaces the selected one, and its
  observations cite the rounds behind them. See the
  [publication README](../source/publication/README.md#model-pages).
- One official run detail tree per selected model.
- A static drill-down from an execution to its subjects and then to every completed episode.
- An episode transcript headed by the disclosed hidden subject (for example, “Finding
  Garfield”), so the reader never loses the context of what the model was trying to identify.
- Question-by-question typed actions beside the edition's exact final factual token, including
  `RATHER_YES` and `RATHER_NO` for qualified ASK turns. GUESS remains three-token.
- Expandable Oracle trails containing the reported source URL and excerpt for each adjudicated
  question, with an explicit warning that this evidence is model-reported rather than
  independently certified.
- A technical panel with requested and resolved component models/providers, routing policy,
  per-provider call/cost/latency totals, fallback counts, reasoning effort, prompt-contract
  versions, token and cache totals, timestamps, and immutable episode/run identifiers.
- Methodology, Guesser isolation, reproducibility, citation, licensing, and downloadable-data
  pages.
- Links to engineering Markdown in the source repository. The build renders Vue editorial
  pages; it does not convert `documentation/` into a second documentation website.

Vue renders tables and explanations from the generated static JSON. Apache ECharts adds
responsive SVG charts and tooltips. Every chart has an ARIA description and equivalent
structured text or table data; meaning never depends on color or pointer hover alone.

The build has separate browser and static-rendering entry points. Static rendering uses a
memory-history router. The browser uses web history and hydrates the existing markup. A
versioned embedded page-state document contains only the existing public manifest,
leaderboard, run, and related result documents needed for the initial route. Browser-only
charts and interactions start after hydration. The shared ECharts module download and SVG
initialization wait until a reserved chart container approaches the viewport; prerendered text,
tables, links, and container dimensions remain available immediately. Charts show a loading
message while they wait. A failed chart collapses to an inline retry button. Retrying requests
the chart module again without reloading the page, and static results remain usable.
Offscreen charts retain pending data updates. Chart refreshes
resize only when dimensions change, and cached route activation resumes observation.
The document preloads the locally bundled normal Latin display and body fonts. Build-time URL
resolution preserves the configured base path and content-hashed asset names.
Umami page views follow successful router navigation after the initial route settles. Initial
alias normalization and same-page query, anchor, or trailing-slash updates add no page view.
Every route is tracked unless it explicitly sets `meta.trackPageview: false`; error and
unavailable routes opt out. Search-engine indexing metadata is independent. Tracker loading
is asynchronous and optional; queued visits retain their own URL, title, and referrer.
Every page view uses the same lazy flow: read the visitor ID from local storage, create and
save a random UUID only if missing or invalid, and attach it. The client identifies the visitor
before the first view and whenever the stored ID changes. The ID identifies a browser profile
on this origin until site storage is cleared; the next tracked view picks up storage changes
without requiring a reload. Generation uses `crypto.randomUUID()` or falls back to
`Math.random()`; denied storage limits persistence to the current page session. Identification
does not add a page view or delay rendering.
Identification includes the browser's IANA time zone as the Umami session property `timezone`.
It is read through `Intl.DateTimeFormat`. The session property `preferred_languages` reads
`navigator.languages` and joins the language tags with commas in browser preference order.
Numeric `viewport_width` and `viewport_height` record `window.innerWidth` and `window.innerHeight`
in CSS pixels when identification runs; resizing alone sends no update. Unavailable, empty, or
invalid properties are omitted independently, without adding requests or page views.
Each prerendered page also links the CSS for its rendered Vue components directly in its head,
using Vite's SSR asset manifest. The browser applies these styles before showing the initial
content, so slow JavaScript cannot expose an unstyled intermediate layout. Complete content,
ordinary links, and search metadata remain in the HTML, including without JavaScript.
Hydration keeps that content in place. The asset manifest remains a build-only file.

Each edition homepage and its editorial/result pages, its model list and model pages, each
selected official run summary, and every subject summary and episode transcript are rendered as
complete HTML. Model pages use the newest run completion in their edition as `lastmod`, because
their subject ranks compare every model in that edition. Run pages include model
identity, provider,
reasoning effort, rank, question score and confidence interval, success and output-contract
results, cost and timing, and links to every subject. Subject pages include the model and subject
identity, aggregate score, trial summaries, and ordinary episode links. Episode pages include
their complete transcript and embedded public run, subject, and episode documents. Vue intercepts
internal navigation only after hydration.

The sitemap contains canonical edition homepages and editorial/result URLs, the shared About
page, each edition's model list and model pages, every selected official run URL, every subject
summary URL, and every episode transcript URL. Aliases are excluded. The route manifest
determines the count, so a cohort change cannot leave the sitemap contract or its tests tied to
an old model count. Every listed page uses unique metadata, a self-referencing canonical URL,
and a content modification time. Subject and round pages use their run's completion time.
A run page also accounts for changes to its displayed rank, including removal of the rank
when a newer run replaces it. Edition pages and Dataset markup use the latest published run
completion in that edition. The shared About page uses the newest across all editions.
A rebuild without new runs therefore keeps every
`lastmod` unchanged. Edition page titles attach the edition to the brand
(`... | Deep20Bench 1.1`) to stay short in search results, and descriptions end with the
edition (`... Edition 1.1.`) so snippets start with the content. Titles, headings, and
descriptions use both search terms, "AI benchmark" and "LLM": the homepage title is
`A Twenty Questions AI Benchmark for LLMs`, and other pages say "AI benchmark" or "AI model"
unless "LLM" is the more precise word. Run pages are titled
`<model> Run, <date> | Deep20Bench 1.1`, distinct from the model page; two same-day runs of
one model use the execution ID instead of the date. Round descriptions state whether the model
identified the subject and how many questions counted. All pages omit crawler
directives and permit crawling and indexing, including episode transcripts, aliases, the generated 404 page, and local draft
previews. Route manifests reject indexing exclusions. The `/story/` alias stays outside the
sitemap.

GitHub Pages hosts this repository at `https://deep20bench.com/`, with base path `/`.
The prerenderer derives CNAME and robots files from the canonical URL on every rebuild. The root `robots.txt` allows
crawling and advertises `https://deep20bench.com/sitemap.xml`. After deployment, submit that
sitemap through Google Search Console. Preserve and verify the original GitHub Pages URL for
`data/deep20bench-v9.json` and its schema through the domain migration. See
Google's [robots.txt location rules](https://developers.google.com/crawling/docs/robots-txt/create-robots-txt)
and [sitemap submission guidance](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap).

Visible text writes answers as Yes, Rather yes, Rather no, No, and Unknown, uses "solved" and
"failed" rounds, "Oracle", and "answer-checking cost", and shows dates as `9 Sep 2026` or
`9 Sep 2026, 10:31 UTC`. Result tables sort by column; ranks keep their published order.
CI-width bands use green, amber, and red for narrow, medium, and wide intervals. Keep width
labels and numeric values visible, and explain that colors describe CI width while question
scores are compared separately. The bands divide the displayed scale into three equal ranges.

Result views use a fixed accent mapping: score is blue, Stability is violet, cost is coral,
time is lime, and Efficiency is teal. The active tab, section labels, summary accent, and
primary chart repeat that mapping. Text labels and chart shapes still carry the meaning.

Short definitions use keyboard- and tap-accessible information popovers inside the related
chart header. They use a third column on wide screens and sit below the explanatory copy when
space is limited. Stability and Efficiency keep their formula and plain-language interpretation
in a contained card aligned with the result panels. Longer steps, examples, and limits use a
native details disclosure inside that card instead of a separate full-width section.
All short explanations use the shared InfoPopover component. Panels open beside their trigger
on phones, tablets, and desktop, flip above it when needed, and remain within the visible
viewport. A small pointer identifies the trigger. Native popovers keep panels above surrounding
content and provide outside-click, Escape, and single-panel dismissal. Close restores focus;
scrolling a trigger out of view closes its panel. Long explanations scroll inside the panel
while the title and close control remain visible. Panels follow resizing and page scrolling.

The story page must distinguish an independent origin from a priority claim. Deep20Bench began
with Patrick Heusser and Markus Tuor developing the initial idea together while playing Twenty
Questions on holiday with their children. The real-world game exposed the useful combination
of broad world knowledge and efficient question-planning. Patrick later designed and vibe-coded
the resulting benchmark.

Prior work is not buried in a generic bibliography. The closest published predecessor receives
prominent treatment: Apple researchers Yizhe Zhang, Jiarui Lu, and Navdeep Jaitly's
Entity-Deduction Arena work on multi-turn planning through hidden-entity games. The page also
curates earlier and later work on overlap-free Twenty Questions evaluation, learned questioning
strategies, adaptive elicitation, and Bayesian experimental design. Each item links to its
primary research or publication page, explains the relevant overlap in plain language, and avoids
claiming that Deep20Bench was first. Deep20Bench's own emphasis is stated as a scope distinction:
black-box comparison, strict Guesser isolation, repeated subject-balanced trials,
evidence-bearing adjudication, and inspectable public provenance.

The compiler emits an allowlisted public dataset. The detailed projection may contain only
post-run subject context, typed actions, protocol answer tokens, Validator explanations,
model-reported Oracle evidence URLs and excerpts, aggregate component telemetry, public model
version metadata, immutable artifact identities, and the typed public Guesser-violation
snapshot. Rejected Guesser turns may include the exact visible provider text, attempt number,
and finish reason from that snapshot.

It must not contain rendered prompts, system instructions, the serialized Guesser conversation,
the opaque variation token, aliases, support-model responses, call identifiers, response
identifiers, provider traces, session identifiers, prompt-cache keys, recovery diagnostics,
credentials, headers, environment values, or other private execution state. It never publishes
an `error-outputs.jsonl` file directly. This is deliberately a typed reconstruction rather than
a dump of internal logs.

The detail compiler is one-way and post-run. Neither its public JSON nor any generated page may
be reused as Guesser conversational state, cache input, retry input, or provider metadata. Tests
walk the complete generated JSON keyspace for forbidden fields and assert that every published
turn comes from the typed episode projection.

## Repository and GitHub Pages layout

Handwritten Markdown lives in `documentation/`; `docs/` is reserved for generated GitHub Pages
output. All new publisher source code remains inside the single dedicated publication boundary:

```text
source/publication/  independent compiler and site source
config/              benchmark and publication configuration
documentation/       handwritten Markdown source
docs/                generated GitHub Pages output only
```

The local build replaces `docs/` atomically after every validation and rendering stage
succeeds. The directory includes `index.html`, static assets, public data downloads, `.nojekyll`,
and no source secrets.

Public JSON is written to a temporary Vite public directory during the build. It is not retained
under `source/publication/site/`. The development server reads committed public data from
`docs/`.

The Vite build uses the configured domain-root base path. The publisher writes full prerendered
HTML for homepage, editorial, run, subject, and episode routes, so direct navigation and refresh
work under GitHub Pages. Local verification uses an
HTTP origin because clean history routes and later route-data requests do not support direct
`file://` navigation.

GitHub Pages publishes from `main` and `/docs`. The single approval in
`AGENTS.md` covers the final push and the Pages deployment it triggers. GitHub does not run
the benchmark or regenerate the site. A keyless CI job may run tests and
`publication build --check`, but it does not need a deployment workflow for this branch-folder
arrangement.

Generated content must be deterministic apart from the declared build time:

- Python and Node dependencies are pinned in lockfiles.
- Records and pages use explicit stable ordering.
- A normal build records one typed UTC timestamp in publication provenance.
- Verification reuses the committed timestamp rather than generating a new value.
- With a fixed timestamp, the same inputs produce byte-identical public datasets.
- `publication build --check` compares the remaining output byte for byte.

## Guesser isolation and caching

Publication occurs only after all relevant model calls. Its dependency direction is one-way,
from durable results to public output.

The benchmark runner never imports the publication package, reads `docs/`, reads generated
JSON, or uses site state for sessions, retries, prompt caches, application caches, scoring, or
report generation. Publication caches and frontend build artifacts are never placed in a
provider cache namespace.

The publication feature is not LLM-backed. Provider prompt caching and application response
caching are therefore not applicable. The compiler recomputes its typed projection from source
artifacts on every build.

Console output follows the repository logging policy: one timestamped concise result for a
successful publication build and one stable failure record with no private artifact contents.

## Verification

Implemented Python tests cover:

- Strict parsing of the signed current protocol-9 manifest contract and rejection of retired
  protocol versions.
- Duplicate-key and integrity-tampering rejection.
- Full completed-trial qualification and latest-qualified-run selection invariants.
- Penalized failures, average aggregation, infrastructure `N/A`, and exact joint ranking ties.
- Deterministic public JSON.
- A public-field allowlist regression check.
- A dependency-boundary check proving the package does not import benchmark, game, Oracle,
  Reviewer, Judge, or OpenRouter execution code.

The typed static route manifest is the source of truth for document metadata. It is published
as `data/routes.json`; Vite embeds its metadata projection in the client bundle. The router
applies those exact values during hydration and navigation, including the full model and subject
names. Navigation labels do not overwrite page titles or descriptions. Indexability and social
metadata follow the destination route, including navigation back from an episode page.
Subject-page titles retain the full model name and reasoning setting, followed by the subject
and site name. The main subject heading also includes model identity.

The site title also supplies `og:site_name` on every generated page. Homepage WebSite JSON-LD
uses the configured title, short title, and canonical domain-root URL alongside the existing
Dataset node. That Dataset has a stable fragment ID and the canonical CC BY 4.0 license URL,
shared with the Data page and footer. The Data page explains data reuse and distinguishes the
software's source-available license. The domain root supports Google's site-name placement requirements.
Static rendering and browser navigation share one page JSON-LD generator. The Data page repeats
the edition's Dataset node with the same `@id`; its `url` names the Data page as the dataset
landing page, and its description lists the published contents. The Data page also has a
BreadcrumbList, and run, subject, and episode pages have a BreadcrumbList from the edition
through results, model, subject, and round. Edition switches update the Dataset identity,
settings, and downloads. Other routes remove the markup, and late document loads cannot
overwrite the current route's structured data.

The static build performs strict Vue and TypeScript checks. Browser validation covers:

- Base-path-safe links for both the production domain root and historical project-path fixtures.
- Complete no-JavaScript content for editorial pages and official run summaries.
- Generated routes, static links, hydration, data downloads, and internal navigation.
- Unique index metadata, self-referencing canonicals, sitemap membership, and the absence of
  robots blocks on successful routes.
- Matching document metadata before and after hydration and during client navigation.
- Desktop and mobile layouts.
- Data-backed tables and responsive SVG charts.
- Keyboard navigation and accessible chart descriptions.

The isolation boundary is enforced structurally: the benchmark runner never imports or invokes
the publisher, and the publisher has no execution-component dependency. Existing game isolation
tests remain the authority for the Guesser-visible request projection.

## Licensing, citation, and future holdouts

Published result data and documentation use CC BY 4.0 so they may be reused, including
commercially, with attribution. The repository provides a precise attribution statement and
`CITATION.cff`.

Project-owned Python and TypeScript code are source-available under a dual-license model:
PolyForm Noncommercial 1.0.0 for noncommercial use, with separate commercial licenses available.
The project is not described as OSI open source. The exact scope and notices should receive legal
review before the first public release.

The first website release covers the transparent public-core cohort. Future private or rotating
holdout subjects remain outside the public repository, publication inputs, and generated site
until they are retired. Publishing a holdout retires it from future secret evaluation.

## References

- [GitHub Pages publishing sources](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
- [Vue](https://vuejs.org/guide/quick-start.html)
- [Vite static deployment](https://vite.dev/guide/static-deploy.html)
- [Apache ECharts ARIA guidance](https://echarts.apache.org/handbook/en/best-practices/aria/)
- [PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0)
- [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/)

## Historical answer provenance

The optional `oracle_cache` public ASK field is an allowlisted attribution to an earlier
execution, model, benchmark, subject, trial, episode, turn, question and answer timestamp.
The transcript visibly labels reused answers and retains the original evidence. Provider call
IDs, internal paths and cache context hashes remain private. Both v10 and the maintained v9
standard-answer projection include this optional field when present. See
[Historical Oracle answers](oracle-history-cache.md).

Same-game sources use the optional `scope: same_episode` public variant. The transcript names
the original turn in that game and provides a jump button, alongside the original evidence.
Internal call IDs remain private. This variant is supported by both v10 and v9.

Cross-game reuse within the current execution uses `scope: same_execution` with the historical
source allowlist. The transcript labels the earlier game in this benchmark run and retains its
trial, turn, original question, timestamp and evidence. Both v10 and v9 support this scope;
internal paths, cache hashes, and provider call IDs remain private.


## Shared released profiles

Execution and publication share the profiles selected by `config/editions.yaml`;
`config/publication.yml` (v3) contains site settings. Edition 1.1 is official; variants are excluded.
Independent readers, historical labels and the v9 compatibility export remain intact.
