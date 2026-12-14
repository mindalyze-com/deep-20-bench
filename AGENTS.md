# Deep20Bench project conventions

## Mandatory: paid calls run only on demand

- Normal tests, regression runs, CI, builds, and routine verification must be offline and must
  not spend money on OpenRouter or any other paid provider. Use mocks or recorded fixtures.
- Never register live Oracle question suites, replay collections, benchmarks, canaries, or
  other paid experiments in the default regression suite or an automatic job.
- Run paid calls only when the user explicitly requests a live run or has authorized a
  specific ongoing live experiment. Having credentials available is not authorization.
  A request to build, fix, test, or verify code does not by itself authorize paid calls.
- Keep live tests marked `integration` and require explicit `--run-paid-tests` opt-in in
  addition to selecting them. Ordinary pytest runs exclude them, even if credentials exist.
- Oracle test/replay harness commands default to preview/export only. Paid execution requires
  an explicit `--live` flag. Saved question collections are on-demand experiment inputs,
  not automatically executed regression tests.
- Keep paid runs bounded to the requested cases/repetitions and respect the user's total
  spending limit, including retries and failed calls. Prefer focused diagnostic questions
  before a larger, explicitly requested live regression run.

## Local commits and external actions

- **Before handing work back to the user, you must merge it into local `main`, remove the
  task's extra worktrees, and delete its temporary branches.** Verify all three steps.
  The only exception is a dedicated branch the user explicitly asks to keep.
- Publish only from verified local `main`. Never push a temporary branch directly to GitHub
  `main`. After publishing, verify that local and remote `main` point to the same commit.
- For now, keep automatic tests disabled for Forgejo pushes and pull requests.
- The user uses `main` and `master` interchangeably to mean the repository's default branch.
  Use its configured name in Git commands.
- A request to commit, publish, or push authorizes the local commit for that work. For a
  publication or push, prepare and verify the scoped changes before committing.
- Requests limited to editing, benchmarking, testing, or building authorize those steps.
  Tags, releases, pull requests, and other external actions require explicit authorization.

## Writing

- Keep replies and notes short, concise, and in simple language.
- Write in English unless the user requests another language. Use hyphens, not em dashes.
- Lead benchmark reports with score or question counts; wins are secondary because most games are won.
- Website copy and documentation: simple and clear, no marketing language. Start a document with
  what it is for; put policy and change notes after that. Website terms follow the public copy
  rules in `documentation/homepage-creation.md#purpose`.

## Required references

Read and follow the relevant detailed specification before changing these areas:

- Prompts, model-visible history, adjudication, provider requests, retries, sessions, tools,
  artifacts, reporting, console logging, or component boundaries:
  `documentation/architecture.md` and `documentation/guesser-output-contract.md`.
- Provider prompt caching or any response/application cache: `documentation/llm-caching.md`.
- Benchmark execution, persistence, observation, logging, or results:
  `source/execution/benchmark/README.md`.
- Game behavior, history, failures, or standalone artifacts: `source/execution/game/Concept.md`
  and `source/execution/game/Usage.md`.
- Oracle, Reviewer, Judge, credentials, or standalone audits:
  `source/execution/oracle/Usage.md`.
- Publication or generated site output: `source/publication/README.md` and
  `documentation/homepage-creation.md`.

## Publication deployment

- All public pages must permit crawling and indexing, including episode transcripts and the
  404 page. Do not emit crawler exclusions in metadata, headers, or robots.txt. Prerender all
  canonical content pages and include them in the sitemap; aliases stay outside the sitemap.
- `deep20-publication build` regenerates the tracked GitHub Pages site in `docs/`. Any commit
  that changes publication source or generated output must include the complete regenerated
  `docs/` tree.
- Treat `docs/data/deep20bench-v9.json` as a long-lived external compatibility URL. If a newer
  publication schema becomes primary, keep publishing this path and update it with all current
  data that can be represented by the v9 contract; do not leave it frozen, rename it, or remove
  it merely because v10 or a later schema exists. Keep its companion v9 schema available and
  document any data that cannot be represented in v9.
- Ask for one approval immediately before pushing to GitHub. Give the final local commit SHA,
  repository, and destination branch `main`. Include the GitHub Pages deployment triggered by
  the push in the same approval. Wait for confirmation of that commit and destination, then
  push the approved revision to `main`.
- Never create, save, or deploy a Codex Sites project, `.openai/hosting.json`, or other Sites
  configuration for this repository.

## Reviews

- Store all review reports and supporting artifacts in `private/reviews/`.
- Keep reviews local and covered by the `/private/` Git ignore rule. Do not force-add them,
  include them in public Git commits or publication output, or recreate a top-level `reviews/`.

## Benchmark editions

- Edition 1.1 (`B-0003` / `qualified_v1`) is official: five ASK answers, three trials per subject,
  ten subjects, 40 questions. Trials belong to scheduling; change defaults only on request.
- `config/editions.yaml` selects the default; `config/edition-profiles/1.1.yaml` is the shared
  execution/publication contract. Preview launches with `--edition 1.1 --dry-run`.
- Explicit overrides that change the contract are variants, excluded from official results.
  Match recorded contracts and check the edition's published leaderboard before comparing.
- Edition 1.0 is historical. Preserve signed records and their original execution labels.

## Long benchmark launches

- On macOS, run full benchmarks in detached `screen` sessions with
  `nohup /usr/bin/caffeinate -i ... </dev/null >>run.log 2>&1 &`. Do not attach them to Codex
  execution sessions.
- Verify `screen`, `caffeinate`, the benchmark process, canaries, manifest, and first turn. No
  live process means interruption. For a clean run, remove only its exact artifacts and use a
  new ID.

## Highest-priority invariant: Guesser isolation

- Edition 1.1 (paired `qualified_v1` profiles) adds only `RATHER_YES` and `RATHER_NO` to the
  final ASK-token vocabulary below; standard profiles keep three tokens. Every directional
  token requires blind review; any exact-token disagreement invokes the Judge. GUESS stays
  `YES`/`NO`/`UNKNOWN`. See `documentation/five-answer-experiment.md`.
- The Guesser is the model under test. Its information boundary overrides convenience,
  observability, performance, caching, and reporting.
- Guesser-visible state is limited to fixed system instructions, the broad category, its own
  structured actions, final `YES`/`NO`/`UNKNOWN` tokens, and the fixed `FORMAT_ERROR` after its
  own invalid output. The initial versioned variation token derives only from base seed and
  trial number, varies by trial, stays paired across subjects and models, appears only in
  `BEGIN`, and contains no subject, execution, model, provider, component, or private-state ID.
- `FORMAT_ERROR` is the only contract-repair channel. It is canonical, versioned,
  subject-independent, and identical for every violation. It says only that the public contract
  failed without semantic adjudication, consumed one turn, and must be retried using its
  displayed wire formats. It never includes malformed output, validation or parser details,
  correctness feedback, subject or adjudicator data, evidence, or private state.
- The Guesser must not access any other component's conversation, prompt, reasoning, response,
  evidence, subject state or identity, tools, traces, logs, files, or private state, directly or
  through sessions, caches, metadata, errors, retries, artifacts, or reports.
- Preserve the blind call projections: Oracle gets trusted subject plus current question;
  Reviewer and Judge get those plus numbered Oracle evidence, but no prior answer, trace,
  episode history, or web access; Validator gets trusted subject plus current guess. Only the
  final protocol answer token returns to the Guesser.
- Oracle `UNKNOWN` is final. Oracle `YES` or `NO` requires independent Reviewer adjudication.
  Agreement is final; disagreement, including Reviewer `UNKNOWN`, requires the blind Judge.
  Required Reviewer or Judge failure is infrastructure failure, never an Oracle fallback.
- Empty, `length`, or other non-`stop` Guesser output without a complete structured action is
  invalid model output, not infrastructure failure. Before the limit it creates one typed,
  counted violation and appends only `FORMAT_ERROR`; the consecutive-violation limit ends in a
  scoring-eligible model failure. The final guess-only opportunity terminates without retry or
  extra count. Raw malformed output never enters visible history.
- Combine privileged data only in post-call audits and final reports, never in later Guesser
  requests or state. Changes to prompts, history, provider requests, sessions, caches, tools,
  audits, reports, retries, or wiring must review this invariant and test the visible projection.

## Project storage

- Keep project code and benchmark results in this repository.
- Use external storage for private investigation data and artifacts.

## General implementation

- Treat every model and provider response as untrusted and validate it locally.
- Reuse or extend an existing source of truth when reasonable. Derive repeated schemas,
  constants, formats, and behavior from one canonical definition.
- Use WebP for raster assets unless tooling or a format-specific requirement prevents it.

## Console logging

- Composition roots configure logging. Component libraries do not configure handlers or emit
  routine `INFO`; their diagnostics use the component logger at `DEBUG`.
- Emit one timestamped `INFO` result per successful major operation and one stable-coded failure.
  Never print prompts, raw responses, evidence, subject details, credentials, headers,
  environment values, or call IDs. Permitted standalone verbose audits and benchmark error
  output remain isolated artifacts, not console output.

## Artifact ownership

- Libraries never choose artifact paths or open files. They persist only through injected typed
  sinks and remain usable with in-memory or null sinks.
- The benchmark root owns persistence. Follow the referenced `error-outputs.jsonl` and public
  snapshot contracts; neither may enter model requests, caches, retries, or later trials.
  Benchmark mode creates no per-trial `audit/` tree or general raw logs.
- Standalone commands retain auxiliary artifacts only through `RunArtifactPolicy` and
  `--verbose`. Artifact policy is reporting-only and never changes requests, prompts, visible
  history, sessions, caches, adjudication, scoring, or typed results.

## LLM caching

- Every LLM-backed feature must explicitly evaluate provider prompt caching, even when the
  decision is disabled. Re-evaluate when prompts, models, routes, pricing, provider policy, or
  expected reuse changes.
- Prompt-prefix caching may reuse computation for an exact prefix but never an earlier Oracle,
  Reviewer, Judge, or Validator answer or extra state. Never add application or provider
  response caching except the explicitly authorized benchmark-only `historical_ask_v1`,
  `same_episode_ask_v1`, and `same_execution_ask_v1` policies in
  `documentation/oracle-history-cache.md`. These policies reuse only fully adjudicated ASK
  answers with compatible contracts and explicit provenance; all isolation rules still apply.
- Keep safe stable prefixes, measure actual cache tokens, discounts, latency, and cost, and
  record route-specific thresholds and pricing. Do not pad without favorable measured
  break-even or claim unmeasured savings.

## Credentials

- Local provider credentials live only in ignored YAML files under `private/`. OpenRouter uses
  `private/openrouter.yml` with `api.api_key`; `private/openrouter.yaml` remains supported.
- Environment variables have priority; OpenRouter uses `OPENROUTER_API_KEY`. Keep files
  owner-only and covered by `/private/`. Never print, audit, publicly hash, or expose credential
  values in exceptions; provider request audits remain credential-free.

## Typed Python interfaces

- Public APIs and cross-component boundaries use concrete, strict, frozen Pydantic models.
  Domain variants use enums and discriminated unions; benchmark, model, execution, subject,
  trial, episode, call, and event identifiers use explicit types.
- Do not expose `Any`, `dict[str, Any]`, untyped dictionaries, or ad-hoc tuples across those
  boundaries. Dictionaries are limited to JSON/YAML serialization and external provider
  protocols; arbitrary provider JSON uses an explicit recursive JSON value type.
- Validate deserialized data into its declared model before business logic. Keep serialization
  at outer boundaries, and pass strict static type checks for new or modified boundary code.
