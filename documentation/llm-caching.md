# LLM caching

This document sets the project rule for LLM caching and records the current caching decision
for each model role, with dated measurements. The project rule comes first, then the
assessment for each role, then dated notes about specific edition launches.

## Project rule

The on-demand direct-Codex experiment identifies injected support providers as
`codex_interactive`. It leaves the registered Gemini Guesser's automatic prefix caching,
prompt, sampling, and telemetry unchanged. Codex support-role caching and tokens are not
controlled or measured by the local adapter. It enables no ASK answer reuse, response caching,
padding, or shared Guesser/support session. No savings are assumed. Its private protocol
records the exact route assessment, actual Gemini usage, and unmetered support-cost limitation.

The shared Guesser category guide changes the fixed prefix in all three profiles. Their
versions are now `stateful-category-guesser-v14-category-guide`,
`stateful-category-guesser-v15-concise-category-guide`, and
`stateful-category-guesser-v16-five-answer-category-guide`. Each uses its existing cache-key
derivation with the new version; older cache probes cannot certify the revised prefix.
The complete guide is fixed and shared across all subjects, preserving prefix reuse without
encoding subject identities, catalog membership, or activation status. Adjudicator prefixes,
routes, pricing, and session boundaries are unchanged. Keep existing route cache policies and
thresholds, measure actual tokens and billing with fresh required probes before a paid launch,
and do not infer cache eligibility or savings from the increased character count. No padding
or response caching is added.

Subject catalog activation is scheduling-only metadata. Catalog entries are projected to the
unchanged `Subject` contract before any LLM-backed component receives them. Status changes do
not change prompt prefixes, subject identity hashes, session keys, or prompt-cache keys.
Existing route caching policies remain applicable; this change adds no LLM calls or response
reuse and claims no cache savings.

Subject-description clarifications change the trusted snapshots supplied to Oracle, Reviewer,
Judge, and Validator. Existing subject-derived keys and full-snapshot matching separate the
revised descriptions from earlier ASK answers. Guesser inputs and fixed role instructions are
unchanged. Keep automatic prefix caching with the existing route settings and no padding;
changed input lengths have no measured cost or cache benefit. Historical runs and saved suites
retain their original descriptions; comparisons require new snapshots and execution IDs.

The `concise_v1` experiment uses separate versioned prefixes for Guesser, primary research,
recovery, Reviewer, and Judge. Cache keys and probe validation use the selected prompt version.
Shorter prompts may no longer reach a route's minimum prefix length; do not pad them or assume
savings. Keep automatic prefix caching and existing route prices/thresholds, measure actual
read/write tokens, latency, and charged cost, and recheck route pricing before a fresh launch.
The prompt revision adds no answer-reuse mechanism; benchmark cache policies remain separate.
See [experiment details](concise-prompt-experiment.md).

Every Deep20Bench component that calls an LLM must evaluate provider-side prompt caching.
That evaluation is not an instruction to turn caching on: the decision must be based on the
selected model, provider behavior, prompt size, repeated-prefix pattern, cache lifetime, and
measured cost.

Deep20Bench distinguishes three mechanisms:

| Mechanism | Meaning | Project decision |
| --- | --- | --- |
| Provider prompt caching | Reuses computation for an exact prompt prefix while generating a fresh response. | Enabled according to the pinned route and measured per component. |
| OpenRouter response caching | Returns a previous complete response for an identical request. | Prohibited for all benchmark LLM calls. |
| Application/client cache | Reuses fully adjudicated ASK answers from compatible history, the current game, or completed games in the current run. | Benchmark-only `historical_ask_v1`, `same_episode_ask_v1`, and `same_execution_ask_v1`, with source attribution. |

Prompt caching is configured through API request fields; telling the model in natural-language
instructions to remember or cache answers does not create a provider cache.

Bounded transport retries for explicit no-result provider statuses resend the identical request
and may therefore receive a provider prompt-cache read. They never reuse a complete response and
do not change which application ASK policies are allowed. Attempt count and retry timing are
measured as transport telemetry, not added to any prompt or cache key. The Oracle's one
diversified research-recovery attempt is different: it is a new semantic request under a
separate fixed prompt, session, and cache namespace. It is not an identical transport retry.

The Guesser cache namespace includes the versioned branch-aware action schema hash. Invalid
structured output is not invisibly retried. It becomes a scored turn; when budget remains, the
next request appends the canonical `FORMAT_ERROR` while excluding the invalid output,
validation details, and recovery metadata from Guesser-visible state.

## Current Oracle assessment

The batch launcher defaults to per-subject historical-answer discovery across models, matching
direct runs. An explicit `--oracle-history-before` freezes one cutoff across models. Saved
batches retain their recorded mode or cutoff for restarts. This default changes history
discovery timing only: provider prompts, sessions, prefix-cache keys,
thresholds, prices, and response-cache prohibitions remain unchanged. The saved batch plan
never enters model requests. No additional provider cache eligibility or savings are claimed.

Removing the research keyword classifier changes only application failure handling: valid
inconclusive research returns UNKNOWN after recovery. Prompts, schemas, routes, sessions,
provider prefix-cache keys, and pricing settings are unchanged, so no new prefix-cache
measurement or saving is claimed. The factual-answer contract version advances to
`oracle-factual-answer-v2-inconclusive-unknown` and separates historical answer reuse and
execution definitions from the earlier behavior. Existing exclusions still prevent
retrieval-exhausted UNKNOWN results from seeding either ASK cache. Actual provider cache
tokens, latency, and cost remain the evidence for reuse; no padding or response caching is added.

Repository Oracle and benchmark configurations select `parallel_search_mode: fast` for new
runs. Omitted settings still mean Basic for historical configuration compatibility.
The `parallel_search_mode` setting separates non-default search tools with a
`parallel-fast`, `parallel-turbo`, or `parallel-advanced` provider prompt-cache suffix. Basic
preserves the existing `parallel` suffix and omitted mode parameter. Primary and recovery
retain their separate upstream namespaces; no-web roles and Guesser requests are unchanged.
Changing the mode can change provider-rendered tool context, retrieval, and cache eligibility.
Retain automatic prefix caching without padding or response reuse. The early Fast diagnostic
runs and their reported measurements were removed. Fresh route measurements are required
before claiming cache reuse, cost savings, or comparable retrieval quality. Existing route
policies and thresholds remain unchanged; measure actual cache tokens, latency, and billing
on future runs.

The Oracle has useful repeated material across questions about one subject:

- The versioned primary or recovery system policy.
- The subject snapshot.
- The strict output schema.
- The web-search tool definition.

The messages, output schema, and tool definition total approximately 2,500 serialized
characters for the Albert Einstein example, or roughly 630 tokens using a deliberately coarse
four-characters-per-token estimate. That estimate does not include the provider-rendered
server-tool context and is not authoritative.

A live repeated-question test on 26 July 2026 reported 4,859 cached input tokens, zero
cache-write tokens, two fresh web searches, and a fresh generated answer. The preceding
identical request reported 4,859 cache-write tokens. This confirms that automatic provider
prompt caching can activate for the complete server-tool request even though the locally
serialized envelope appears short. It does not yet prove useful cache reuse when successive
questions differ.

OpenAI prompt-cache hits require an exact shared prefix. Static content should precede the
question, and the model, tools, and structured-output schema must remain identical. OpenRouter
can improve routing locality with `prompt_cache_key` or `session_id`, but routing cannot make a
sub-threshold prompt cacheable.

The dated OpenAI assessments below use a 1.25 cache-write multiplier and a separate cache-read
price. The retained Guesser/Validator estimates are frozen accounting inputs, not a claim
about every current OpenAI or OpenRouter route. Padding a short prompt can cost more under
that pricing model, especially if calls are spaced beyond the cache lifetime or few questions
share the exact prefix. Use the exact route's current metadata and actual billing for a new
assessment.

Current decision:

1. Do not enable OpenRouter response caching. It returns a prior response verbatim, conflicts
   with the live-web/fresh-execution contract, and only hits for identical complete requests.
2. Only benchmarks enable ASK answer reuse: historical loading uses `historical_ask_v1`;
   the engine stores live answers for repeated questions in one game under `same_episode_ask_v1`.
   The benchmark adds eligible completed-game answers under `same_execution_ask_v1` for later games.
   A hit makes no provider request; prompt caching on misses remains unchanged.
3. Do not pad the Oracle prompt or add caching-only instructions.
4. Leave provider automatic prompt caching available. Record `cached_input_tokens` and
   `cache_write_tokens` in nested metrics and the full provider usage object in both the
   privileged audit and the sanitized per-call result audit.
5. Use a stable subject/run session key and a prompt cache key derived from the prompt version
   and subject snapshot. Continue measuring realistic sequences of different questions within
   the provider's cache lifetime before claiming savings.

Primary and recovery research use distinct prompt versions, session namespaces, and cache
keys. The recovery request contains the same trusted subject and current question, but no
primary query, answer, evidence, outcome, provider trace, or history. Its fixed prompt selects
alternative strategies by question family. This separation prevents a cache or sticky-routing
hint from becoming a channel for prior research state. Recovery is expected to be uncommon, so
its cache reads, writes, latency, search count, and cost must be measured separately. It is not
padded and no savings are assumed.

Revisit this decision when prompts, search mode, models, routes, prices, retention, or expected
reuse change. Multi-question game metrics are available for these assessments.

## Reviewer and Judge assessment

The no-web Reviewer and Judge each have a stable system policy and structured-output schema,
followed by a variable trusted subject snapshot, question, and numbered evidence excerpts.
Standard and concise prefixes include the bounded, labelled model-knowledge fallback.
Qualified review remains evidence-only; only its Judge can use knowledge under the explicit
`judge_stable_knowledge_v1` policy. The selected versions and schemas keep those prefixes
separate. Their prompts are not padded to cross a provider cache threshold.

The current Reviewer route is `google/gemini-3.5-flash-lite` pinned to Google AI Studio. The
Judge keeps the exact `anthropic/claude-opus-5` model and uses OpenRouter automatic backend
routing. These models were selected independently from the OpenAI research Oracle to reduce
correlated model-family errors. Cache thresholds, write/read pricing, and controls may differ
between the resolved Judge providers, so measurements and savings claims must remain role- and
resolved-provider-specific.

Each role uses a distinct session namespace and a prompt-cache key derived from its role,
prompt version, and subject snapshot. Neither namespace is shared with the Oracle, Guesser,
Guess Validator, or the other quality-control role. Automatic provider prefix caching remains
available. Fresh role calls never reuse a prior response. A benchmark ASK cache hit instead
bypasses the complete adjudication pipeline and retains its original provenance. Every fresh
call records cache reads, writes, input tokens, cost, and latency. No savings are claimed
until representative repeated-question runs demonstrate actual role-specific cache reuse and
a favorable write/read break-even.

## Guess Validator generic-kind assessment

`strict-guess-validator-v2-generic-kinds` adds explicit acceptance rules for general kinds
and their subtypes. It changes only the Validator's fixed system prefix. The existing
Validator cache key already includes its prompt version, configuration ID, and trusted
subject; the new version separates this prefix from v1. Its session and cache namespaces
remain isolated from every other role. Only the subject and current guess follow the fixed
prefix; previous questions, decisions, evidence, and explanations remain absent.

Retain the configured exact GPT-5.6 Luna/OpenAI route and automatic best-effort prompt caching.
The configuration records a 1,024-token threshold and a 300-second observation window.
The local 6 September 2026 targeted validation
made ten fresh calls on that route. Inputs ranged from 581 to 615 tokens, with no cache reads
or writes. Total billed cost was $0.0020352 and summed provider latency was 19.474 seconds.
The endpoint metadata captured for that validation
reported standard prices of $0.20 per million input tokens, $1.20 output, $0.02 cache read,
and $0.25 cache write. These differ from the retained configuration's historical input/cache
price estimates; this check uses actual provider billing and changes no route or catalog price.
The longer prompt remained below the configured threshold, so no cache savings are claimed.
Do not pad, reuse responses, or share privileged conversation state. Historical Validator
calls retain their original version and billing. The validation report and route snapshot
remain private supporting artifacts.

## Guesser assessment and enforcement

The Guesser is one logical episode session, but OpenRouter remains stateless. Deep20Bench sends
the full visible transcript on every call and uses a stable episode `session_id` for sticky
routing. It also sends a stable `prompt_cache_key` derived from the Guesser configuration,
prompt version, and the prompt-relevant `max_questions` value. Reporting and eligibility fields
such as `benchmark_mode`, Oracle-evidence retention, and Guesser-conversation retention are
excluded from the namespace because they do not change the provider request. Hidden provider
reasoning is neither persisted nor replayed.

The default question limit was reduced from 50 to 40 on 6 September 2026. All Guesser profiles
render the configured number through their existing prompt templates; template versions and
schemas are unchanged. The existing `max_questions` cache-key field separates the 40- and
50-question prefixes. The transcript remains append-only, and all privileged role boundaries
remain unchanged. Keep automatic prefix caching, route thresholds, and configured prices;
the shorter maximum episode offers fewer possible prefix reuses, so no cost or cache saving
is assumed. Measure actual tokens, latency, and cost on future runs. No response caching or
padding is added.

Messages are append-only and canonically serialized. The fixed instructions, configured output
format, model parameters, and earlier action/answer messages remain an exact prefix; strict
routes also keep the same structured-output schema. Only the new tail changes. A contract
failure appends the same fixed correction tail for every subject and parser failure; the
malformed response itself is absent. Final-turn enforcement happens in the engine without
changing the configured output format.

Ox Alpha is registered in JSON-object mode because its pinned Stealth endpoint did not
advertise strict JSON Schema support on 23 August 2026. That choice changes only the configured
provider response-format parameter: the stable prompt, local action schema, visible history,
and scored recovery remain unchanged. The endpoint advertised zero input and output prices and
did not advertise implicit prompt caching. Its configuration therefore keeps automatic caching
as best effort, records any reported cache telemetry, and claims no cache savings.

Gemini 3.8 Flash (`M-0021`) uses the Google AI Studio route with automatic best-effort
prefix caching. On 4 September 2026, the
[OpenRouter endpoint metadata](https://openrouter.ai/api/v1/models/google/gemini-3.8-flash/endpoints)
advertised implicit caching, $0.75 per million input tokens, $3.75 per million output tokens,
and $0.075 per million cache-read tokens for that standard route. The saved assessment marked
these introductory prices for reassessment after 31 December 2026; new launches still require
a current route check. The configuration uses a 4,096-token minimum and a 300-second
observation window. Check Google's [context-caching documentation](https://ai.google.dev/gemini-api/docs/caching)
alongside route metadata when reassessing them; implicit retention varies and is not guaranteed. Automatic cache writes
use the normal input rate without explicit cache storage. The existing fixed instructions and
append-only visible transcript supply the shared prefix. Short games may stay below the
threshold, so no padding or explicit cache breakpoint is added and no savings are assumed.
Reported reads, writes, discounts, cost, and latency remain the evidence for actual reuse.

GPT-6 Astra (`M-0022`) uses `openai/gpt-6-astra` pinned to OpenAI with high reasoning
and automatic best-effort prefix caching. On 4 September 2026, the
[OpenRouter endpoint metadata](https://openrouter.ai/api/v1/models/openai/gpt-6-astra/endpoints)
advertised standard-route prices of $10 per million input tokens, $50 per million output
tokens, $1 per million cache-read tokens, and $12.50 per million cache-write tokens.
The saved configuration uses a 1,024-token minimum, a 1,800-second observation window, and
the 1.25 write multiplier. Consult [OpenAI's caching documentation](https://developers.openai.com/api/docs/guides/prompt-caching)
and the exact OpenRouter route before a new assessment; the observation window is not a
guarantee of cache retention. The captured OpenRouter endpoint metadata marked implicit caching as unsupported,
so actual route reuse remains unverified. The existing stable prefix is retained without
padding or explicit breakpoints; no cache savings are assumed.

The local 4 September 2026 opening-turn smoke test
passed the strict Guesser action contract on the expected model/provider with one request,
588 input tokens, 99 output tokens, 6.035 seconds of latency, and $0.01083 cost. It reported
zero cache-read/write tokens and no cache discount. This sub-threshold canary establishes
route and output-contract operation only; it does not establish cache reuse or game performance.
The supporting canary record remains private.

GLM-5.3-Flash (`M-0023`) is a new registration, separate from the historical Ox Alpha
registration (`M-0017`). It uses `z-ai/glm-5.3-flash` pinned to Z.AI with high reasoning,
JSON-object output, and automatic best-effort prefix caching. The
[OpenRouter endpoint metadata](https://openrouter.ai/api/v1/models/z-ai/glm-5.3-flash/endpoints)
on 8 September 2026 advertised $0.075 input, $0.25 output, and $0.015 cache reads per
million tokens. Z.AI's 50% promotion ends on 9 September 2026 at 16:00 UTC; reassess these
estimates before later launches. Undiscounted input/output/cache-read rates are
$0.15/$0.50/$0.03. No separate cache-write rate was advertised.

The endpoint marked implicit caching as unsupported and published no minimum prefix or
retention guarantee. The configuration retains the existing 1,024-token and 300-second
observation defaults, not verified provider thresholds. Keep the fixed instructions and
append-only visible transcript without padding or explicit cache storage. Record actual
reads, writes, discounts, latency, and billing; no cache savings are assumed. JSON-object
mode uses the same strict local action validation and canonical FORMAT_ERROR recovery.
Neither the new route nor its cache namespace introduces privileged Guesser state or
Guesser response reuse.

MiniMax M3 (`M-0024`) uses `minimax/minimax-m3` pinned to CoreWeave with high reasoning
through OpenRouter's generic reasoning control, strict JSON Schema output, and provider seed
support. On 8 September 2026, the
[OpenRouter endpoint metadata](https://openrouter.ai/api/v1/models/minimax/minimax-m3/endpoints)
advertised the CoreWeave FP4 route at $0.23 input, $0.96 output, and $0.05 cache reads per
million tokens, with no separate cache-write price. The route did not advertise implicit
caching or publish a minimum prefix or retention guarantee. The 1,024-token and 300-second
values are observation defaults, not verified provider guarantees.

Keep automatic best-effort exact-prefix caching and the existing fixed instructions and
append-only visible transcript. Do not pad prompts, add explicit cache storage, or reuse
Guesser responses. Record actual cache tokens, discounts, latency, and billed costs; no cache
savings are assumed. The separate configuration namespace preserves all Guesser isolation
boundaries. Recheck this route's prices and capabilities before later launches.

Muse Spark 1.3 Contributor (`M-0026`) uses `meta/muse-spark-1.3-contributor` pinned to
Meta with high reasoning, strict JSON Schema output, and no provider seed. On
9 September 2026, the
[OpenRouter endpoint metadata](https://openrouter.ai/api/v1/models/meta/muse-spark-1.3-contributor/endpoints)
advertised $0.10 input, $0.20 output, and $0.002 cache reads per million tokens, with no
separate cache-write price. The endpoint marked implicit caching as unsupported and did not
publish a minimum prefix or retention guarantee. The 1,024-token and 300-second values are
observation defaults; the 1.00 write multiplier is an accounting estimate, not a measured rate.

Keep automatic best-effort exact-prefix caching with the existing fixed instructions and
append-only visible transcript. The configuration ID separates its Guesser cache namespace.
No padding, explicit cache storage, response reuse, or privileged state is added. This
registration was checked offline against public route metadata; actual cache reads, writes,
discounts, latency, and billed costs remain unmeasured. Recheck the route before a paid launch.
The [Contributor tier](https://openrouter.ai/meta/muse-spark-1.3-contributor) permits Meta to use
submitted prompts and outputs to improve its products; this registration retains that tier
explicitly in its model slug and display name.

Grok 4.7 (`M-0027`) uses `x-ai/grok-4.7` pinned to xAI with high reasoning, strict JSON
Schema output, and provider seed support. On 26 September 2026, the
[OpenRouter endpoint metadata](https://openrouter.ai/api/v1/models/x-ai/grok-4.7/endpoints)
advertised $1.60 input and $0.40 cache reads per million tokens on the standard xAI route,
but no separate cache-write price, minimum prefix, or retention guarantee. The configuration
therefore keeps automatic best-effort caching with the existing 1,024-token and 300-second
observation defaults and a 1.00 write multiplier. No padding, explicit storage, or response
reuse is added, and no cache saving is assumed. The opening-turn canary passed the exact route
and strict action contract with 322 output tokens and 6,044 milliseconds of latency.

GPT-6 Luna (`M-0028`) and GPT-6 Sol (`M-0029`) use their exact OpenAI slugs, pinned to
OpenAI with high reasoning, strict JSON Schema output, and provider seed support. On
26 September 2026, their
[Luna](https://openrouter.ai/api/v1/models/openai/gpt-6-luna/endpoints) and
[Sol](https://openrouter.ai/api/v1/models/openai/gpt-6-sol/endpoints) endpoint metadata
advertised standard input/cache-read prices of $0.10/$0.01 and $2/$0.20 per million tokens.
OpenAI documents cache writes at 1.25 times input and a 30-minute cache option for GPT-5.6 and
later. Both configurations use a 1,024-token minimum, a 1,800-second observation window, and
the 1.25 write multiplier. Keep the fixed prefix and append-only history without padding,
explicit breakpoints, or response reuse. The opening-turn canaries passed the exact routes and
strict action contract: Luna used 204 output tokens and 3,523 milliseconds; Sol used 143 output
tokens and 4,870 milliseconds. These single calls do not measure prefix reuse or savings.

Claude Opus 5.5 (`M-0030`) uses `anthropic/claude-opus-5.5` pinned to Anthropic with high
reasoning, strict JSON Schema output, and no provider seed. Anthropic documents a 512-token
minimum, five-minute cache writes at 1.25 times input, and cache reads at $0.20 per million
tokens. OpenRouter advertised the matching $4 input and $0.20 cache-read prices on
26 September 2026. The configuration uses `ephemeral_5m`, the documented 512-token minimum,
a 300-second lifetime, and the 1.25 write multiplier. Keep the existing exact-prefix policy
without padding or response reuse. The opening-turn canary passed the exact route and strict
action contract with 100 output tokens and 5,354 milliseconds of latency. It does not establish
cache reuse or savings.

GPT-6.1 Sol (`M-0031`) uses `openai/gpt-6.1-sol` pinned to OpenAI with high
reasoning, strict JSON Schema output, and provider seed support. On 29 September 2026,
[OpenRouter endpoint metadata](https://openrouter.ai/api/v1/models/openai/gpt-6.1-sol/endpoints)
advertised standard OpenAI input/cache-read/cache-write prices of $2/$0.10/$2.50 per
million tokens below the 272,000-token pricing tier. The configuration retains automatic
best-effort caching, the existing 1,024-token minimum and 1,800-second observation window,
and a 1.25 write multiplier. The threshold and window are observation settings inherited
from GPT-6 Sol, not a new route-specific measurement. Keep the fixed prefix and append-only
history without padding, explicit storage, or response reuse. The opening-turn canary passed
the exact route and strict action contract with 90 output tokens and 4,413 milliseconds of
latency. This single call does not establish prefix reuse or cache savings.

Claude Sonnet 5.5 (`M-0032`) uses `anthropic/claude-sonnet-5.5` pinned to Anthropic
with high reasoning, strict JSON Schema output, and no provider seed. On 30 September 2026,
[OpenRouter endpoint metadata](https://openrouter.ai/api/v1/models/anthropic/claude-sonnet-5.5/endpoints)
advertised $2 input, $10 output, $0.20 cache reads, and $2.50 five-minute cache writes per
million tokens. [Anthropic's caching documentation](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
sets a 512-token minimum. The configuration uses best-effort `ephemeral_5m`, that minimum,
a 300-second lifetime, and a 1.25 write multiplier. Keep the fixed prefix and append-only
visible history without padding or response reuse. The edition 1.1 `qualified_v1` opening-turn
canary passed the exact route and strict action contract with one request, 1,570 input tokens,
54 output tokens, 3,080 milliseconds of latency, and $0.004463 cost. It reported 1,566 cache-write
tokens and zero cache-read tokens. This verifies cache creation, not prefix reuse, savings, or
game performance. The supporting record remains under `private/reviews/sonnet55-smoke-20260930/`.

Muse Wonder (`M-0033`) uses `meta/muse-wonder` pinned to Meta with high reasoning,
strict JSON Schema output, and no provider seed. On 13 October 2026,
[OpenRouter endpoint metadata](https://openrouter.ai/api/v1/models/meta/muse-wonder/endpoints)
advertised $4 input, $20 output, and $0.20 cache reads per million tokens, with no
separate cache-write price. The endpoint marked implicit caching as unsupported and did not
publish a minimum prefix or retention guarantee. The 1,024-token and 300-second values are
observation defaults inherited from the existing Meta registration; the 1.00 write multiplier
is an accounting estimate, not a measured rate.

Keep automatic best-effort exact-prefix caching with the fixed instructions and append-only
visible transcript. The configuration ID separates its Guesser cache namespace. No padding,
explicit cache storage, response reuse, or privileged state is added. The authorized edition
1.1 `qualified_v1` opening-turn canary passed the exact Meta route and strict action contract
with one request, 608 input tokens, 488 output tokens (446 reasoning), 7,086 milliseconds of
latency, and $0.012192 cost. It finished with `stop` and reported zero cache-read/write tokens.
This verifies route and contract operation, not prefix reuse, savings, or game performance.
The supporting record remains under `private/reviews/muse-wonder-20261013/smoke.json`.
No cache savings are assumed. Recheck the exact route before later paid launches.

Gemini 4 Argon (`M-0034`) uses `google/gemini-4-argon` pinned to Google Vertex with high
reasoning, strict JSON Schema output, seed support, and disabled fallbacks. On 14 October
2026, [OpenRouter endpoint metadata](https://openrouter.ai/api/v1/models/google/gemini-4-argon/endpoints)
advertised introductory standard global Vertex prices of $2 per million input tokens,
$10 per million output tokens, and $0.10 per million cache-read tokens. The endpoint listed
$0.1875 per million cache-write tokens but marked implicit caching unsupported. Google's
[Vertex guide](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/guides/gemini-4-argon)
documents automatic implicit caching from 6,144 shared-prefix tokens and a 15-20 minute
retention window. The direct Gemini API documents a different 4,096-token threshold; it is
not used for this Vertex registration.

Keep automatic best-effort prefix caching with the existing fixed instructions and append-only
visible transcript. The configuration uses the Vertex threshold and a conservative 300-second
observation window. Its 1.00 write multiplier is an automatic-input accounting estimate, not
the explicit storage price or a measured cache-write rate. No padding, explicit cache storage,
response reuse, or privileged state is added. Actual OpenRouter cache reads, writes, billing,
and latency determine whether this route reuses prefixes; no savings are assumed. Recheck
introductory pricing before later paid launches.

The authorized `qualified_v1` opening-turn canary passed on 14 October 2026 with one
request and a valid ASK action. It resolved to `google/gemini-4-argon` on Google Vertex,
finished with `stop`, and reported 1,104 input tokens, 1,221 output tokens (1,168 reasoning),
17,226 milliseconds of latency, and $0.014418 cost. Cache-read and cache-write tokens were
both zero. This verifies the route and action contract, not prefix reuse or game performance.
The supporting record is `private/reviews/gemini4-20261014/smoke.json`.

Date: 2026-10-23T17:50:39+02:00

Claude Haiku 5.5 (`M-0035`) uses `anthropic/claude-haiku-5.5` pinned to Anthropic
with high reasoning, strict JSON Schema output, no provider seed, and disabled fallbacks.
[OpenRouter endpoint metadata](https://openrouter.ai/api/v1/models/anthropic/claude-haiku-5.5/endpoints)
advertises reasoning effort and structured outputs, but no seed parameter. Prices per million
tokens below 100,000 prompt tokens are $0.10 input, $0.50 output, $0.01 cache reads, and
$0.125 five-minute cache writes; the advertised rates increase fivefold from that tier.
[OpenRouter's caching guide](https://openrouter.ai/docs/guides/best-practices/prompt-caching)
documents a 512-token minimum and five-minute lifetime. The configuration uses best-effort
`ephemeral_5m`, that minimum, a 300-second lifetime, and a 1.25 write multiplier.

Keep the fixed prefix and append-only visible transcript, with a separate configuration
namespace and no padding, response reuse, or privileged state. Registration was checked against
public metadata and offline tests. Recheck the exact route before later paid launches.

Date: 2026-10-23T17:53:39+02:00

The authorized edition 1.1 `qualified_v1` opening-turn canary passed the exact Anthropic route
and strict action contract with one request and a valid ASK action. It finished with `stop`,
using 1,570 input tokens, 179 output tokens (132 reasoning), 5,189 milliseconds of latency,
and $0.00028565 cost. It reported 1,566 cache-write tokens and zero cache-read tokens.
Retries were disabled; the registered output ceiling and timeout were retained. This verifies
route operation and cache creation, not prefix reuse, savings, or game performance. The
supporting record is `private/reviews/haiku55-smoke-20261023/smoke-175334.json`.

Date: 2026-10-27T08:09:15+01:00

GPT-6.1 Terra (`M-0036`) uses `openai/gpt-6.1-terra` pinned to OpenAI with high
reasoning, strict JSON Schema output, provider seed support, and disabled fallbacks.
[OpenRouter endpoint metadata](https://openrouter.ai/api/v1/models/openai/gpt-6.1-terra/endpoints)
advertised standard input/output/cache-read/cache-write prices of $1/$5/$0.05/$1.25 per
million tokens below 272,000 prompt tokens. Above that tier, the advertised rates are
$2/$7.50/$0.10/$2.50. The endpoint marked implicit caching as unsupported.
[OpenRouter's caching guide](https://openrouter.ai/docs/guides/best-practices/prompt-caching)
documents automatic OpenAI caching from 1,024 prompt tokens. The configuration uses
best-effort automatic caching, that minimum, a 1,800-second observation window inherited
from GPT-6.1 Sol, and a 1.25 write multiplier. The window is not a measured retention guarantee.
Keep the fixed prefix and append-only visible history without padding or response reuse;
no cache savings are assumed. Recheck the exact route before later paid launches.

The authorized edition 1.1 `qualified_v1` opening-turn canary passed the exact OpenAI route
and strict action contract with one request and a valid ASK action. It finished with `stop`,
using 759 input tokens, 66 output tokens (30 reasoning), 3,681 milliseconds of latency,
and $0.001089 cost. It reported zero cache-read/write tokens and no reported cache discount.
Retries were disabled; the registered 32,768-token output ceiling and 120-second timeout
were retained. This sub-threshold call verifies routing and the action contract; prefix
reuse and game performance remain unmeasured. The supporting record is
`private/reviews/terra61-smoke-20261027/smoke.json`.

Date: 2026-10-28T21:01:54+01:00

DeepSeek V4.1 Flash 1017 (`M-0037`) uses the October 17 snapshot
`deepseek/deepseek-v4.1-flash-1017`, pinned to DeepInfra with high reasoning,
strict JSON Schema output, advertised seed support, and disabled fallbacks.
[OpenRouter endpoint metadata](https://openrouter.ai/api/v1/models/deepseek/deepseek-v4.1-flash-1017/endpoints)
advertised automatic prefix caching and standard FP8 input/output/cache-read prices of
$0.098/$0.294/$0.00294 per million tokens, including a 51% discount. Other service tiers
have different prices; recheck the selected route and discount before later live runs.
No separate cache-write price was advertised. Keep the 1.00 write multiplier and automatic
best-effort caching. The inherited 1,024-token minimum and 300-second window are observation
settings, not verified provider thresholds or retention guarantees.

The existing fixed prefix and append-only visible transcript remain unchanged, with no
padding, explicit cache storage, response reuse, or shared privileged state. The authorized
edition 1.1 `qualified_v1` opening-turn canary passed the exact model/provider route and
strict action contract with one valid ASK response, HTTP 200, and a `stop` finish. It used
625 input tokens and 339 output tokens (293 reasoning), took 7,019 milliseconds, and cost
$0.000160916. Cache-read/write tokens were zero and no cache discount was reported. Retries
were disabled; the registered 32,768-token output ceiling and 120-second timeout were retained.
Seed support was checked in metadata; the existing canary sends no provider seed. Prefix reuse,
cache savings, and game performance remain unmeasured. The supporting record is
`private/reviews/deepseek41-flash-smoke-20261028/smoke.json`.

Date: 2026-11-09T21:27:44+01:00

Claude Fable 5.2 (`M-0038`) uses `anthropic/claude-fable-5.2` pinned to Anthropic
with high reasoning, strict JSON Schema output, and disabled fallbacks. The standard
endpoint advertises structured output and reasoning effort. It omits provider seed support.
Advertised prices per million tokens are $8 input, $40 output, $0.20 cache reads, and
$10 five-minute cache writes.
[OpenRouter endpoint metadata](https://openrouter.ai/api/v1/models/anthropic/claude-fable-5.2/endpoints)

The configuration keeps the fixed prefix and append-only visible history with best-effort
`ephemeral_5m`, a 512-token minimum, a 300-second lifetime, and a 1.25 write multiplier.
It adds no padding or response reuse.
[Anthropic prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)

The edition 1.1 `qualified_v1` opening-turn canary passed on the configured model and
provider with one valid `ASK`, HTTP 200, and finish reason `stop`. With retries disabled
and a 4,096-output-token cap for the probe, it used 1,570 input tokens and 120 output
tokens (62 reasoning), took 5,405 milliseconds, and cost $0.020492. It recorded 1,566
cache-write tokens and zero cache-read tokens. The single call confirms cache creation.

Date: 2026-11-10T20:01:25+01:00
Gemini 4 Carbon (`M-0039`) uses `google/gemini-4-carbon` pinned to Google Vertex
with high reasoning, strict JSON Schema output, and fallbacks disabled. OpenRouter lists
seed support and introductory standard global prices of $2 input, $10 output, and $0.10
cache reads per million tokens. The metadata lists $0.1875 per million cache-write tokens
and marks implicit caching unsupported on that endpoint. Recheck the prices after
30 November 2026.
[OpenRouter endpoint metadata](https://openrouter.ai/api/v1/models/google/gemini-4-carbon/endpoints)

Google documents implicit prefix caching from 4,096 tokens. The configuration uses that
minimum with automatic best-effort caching, the existing stable prefix, and a 300-second
observation window. It uses standard input prices for estimated write accounting and adds
no padding, explicit cache storage, or response reuse. Prefix reuse through OpenRouter and
retention for this route are unmeasured.
[Google Cloud model documentation](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/gemini/4-carbon)

The first edition 1.1 opening-turn probe reached the pinned model and provider. It used
1,107 input tokens and hit the 4,096-token output cap before returning a complete action.
It finished with `length` in 65.9 seconds at a cost of $0.043174. It reported zero cache
reads and writes. The existing canary sends no provider seed.

The follow-up passed with the registered 32,768-token cap and returned a valid `ASK` with
finish reason `stop`. The call used 1,107 input tokens and 3,942 output tokens, including
3,888 reasoning tokens. It took 62.4 seconds and cost $0.041634, with zero cache reads
or writes. Both probes used one request each. The records are under
`private/reviews/gemini4-carbon-smoke-20261110/`.

Date: 2026-11-13T07:45:55+01:00
Gemini 4 Hydrogen (`M-0040`) uses `google/gemini-4-hydrogen` pinned to Google Vertex
with high reasoning, strict JSON Schema output, and fallbacks disabled. OpenRouter lists
seed support and standard global prices of $1.50 input, $7.50 output, and $0.075 cache
reads per million tokens. Its endpoint metadata lists $0.0833 per million cache-write
tokens and marks implicit caching unsupported.
[OpenRouter endpoint metadata](https://openrouter.ai/api/v1/models/google/gemini-4-hydrogen/endpoints)

Google documents automatic implicit caching for shared prefixes of at least 4,096 tokens.
The configuration uses the existing stable prefix, automatic best-effort caching, and a
300-second observation window. Estimated write accounting uses the standard input price.
Cache reuse and retention through OpenRouter remain unmeasured.
[Google Cloud model documentation](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/gemini/4-hydrogen)

The edition 1.1 opening-turn canary returned a valid `ASK` with finish reason `stop`
on the pinned route. One request at the registered 32,768-token output cap used 1,107
input tokens and 136 output tokens, including 92 reasoning tokens. It took 2.001 seconds
and cost $0.0026805. The prompt was below the documented threshold and the call recorded
zero cache reads and writes. The canary did not send a provider seed. The record is in
`private/reviews/gemini4-hydrogen-smoke-20261113/smoke.json`.

Date: 2026-11-17T22:41:38+01:00
GPT-6.2 Sol (`M-0041`) uses `openai/gpt-6.2-sol` pinned to the standard OpenAI
endpoint, with high reasoning, strict JSON Schema output, and fallbacks disabled.
OpenRouter lists seed support and standard prices of $2 input, $10 output, $0.10
cache reads, and $2.50 cache writes per million tokens. The endpoint metadata
marks implicit caching unsupported.
[OpenRouter endpoint metadata](https://openrouter.ai/api/v1/models/openai/gpt-6.2-sol/endpoints)

OpenAI documents a 1,024-token minimum and a 30-minute default lifetime. The
configuration uses those values for best-effort observation of the existing stable
prefix. Cache reuse and retention through OpenRouter remain unmeasured.
[OpenAI prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching)

The single Edition 1.1 opening-turn request returned a valid `ASK` with finish
reason `stop` in 3.483 seconds for $0.002622. It used 801 input and 102 output
tokens, including 64 reasoning tokens, and reported zero cache reads or writes.
The canary did not send a provider seed.

Date: 2026-11-20T10:26:14+01:00
Gemini 4 Neon (`M-0042`) uses `google/gemini-4-neon` pinned to Google Vertex
with high reasoning, strict JSON Schema output, and fallbacks disabled. OpenRouter
lists seed support and standard global prices of $3 input, $15 output, $0.15 cache
reads, and $0.0833 cache writes per million tokens. The endpoint metadata marks
implicit caching unsupported.
[OpenRouter endpoint metadata](https://openrouter.ai/api/v1/models/google/gemini-4-neon/endpoints)

Google documents automatic implicit caching for shared prefixes of at least 4,096
tokens. The configuration uses that threshold, the existing stable prefix, and a
300-second observation window. Estimated write accounting uses the standard input
price. Cache reuse, retention, and savings through OpenRouter remain unmeasured.
[Google Cloud developer guide](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/guides/gemini-4-neon)

One edition 1.1 opening-turn request with an 8,192-token output cap returned a
valid `ASK` with finish reason `stop` on the pinned route in 6.952 seconds. It cost
$0.011856 and used 1,107 input and 569 output tokens, including 523 reasoning tokens.
The prompt was below the documented cache threshold, and the reported cache reads
and writes were both zero. The canary sent no seed. The record is in
`private/reviews/gemini4-neon-smoke-20261120/smoke.json`.

Date: 2026-11-21T11:47:52+01:00
GPT-6.2 Astra (`M-0043`) uses `openai/gpt-6.2-astra` pinned to the standard OpenAI
endpoint with high reasoning, strict JSON Schema output and fallbacks disabled.
OpenRouter lists seed support, a 128,000-token completion limit and standard prices
of $8 input, $40 output, $0.40 cache reads and $10 cache writes per million tokens.
The registered output cap is 32,768 tokens. The endpoint metadata marks implicit
caching unsupported.
[OpenRouter endpoint metadata](https://openrouter.ai/api/v1/models/openai/gpt-6.2-astra/endpoints)

The configuration uses best-effort automatic prefix caching with the existing stable
prefix. OpenAI documents a 1,024-token minimum and a 30-minute default lifetime.
The benchmark uses 30 minutes as its observation window for this route.
[OpenAI prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching)

One edition 1.1 opening-turn request with an 8,192-token output cap returned a valid
`ASK` with finish reason `stop` on the pinned route in 3.170 seconds. It cost $0.008928
and used 801 input and 63 output tokens, including 25 reasoning tokens. The prompt
was below the documented cache threshold and reported zero cache reads or writes.
The canary sent no seed. The record is in
`private/reviews/astra62-benchmark-20261121/smoke.json`.

In the 30-game edition 1.1 run `BX-20261121-B-0003-official-M0043-001`, OpenRouter
reported 349,091 cached input tokens across 254 of 467 Guesser calls and 41,992
cache-write tokens. Median Guesser call latency was 3.00 seconds.

Date: 2026-12-01T22:37:20+01:00
Kimi K3.1 Pro (`M-0044`) uses `moonshotai/kimi-k3.1-pro` on Decart with high
reasoning and a 32,768-token output cap. OpenRouter lists one active Decart endpoint
(`decart/mxfp4`) with strict JSON Schema, seed support and a 943,718-token output
limit. Its discounted prices per million tokens are $1.24 for input, $6.20 for
output and $0.124 for cache reads.
[OpenRouter endpoint metadata](https://openrouter.ai/api/v1/models/moonshotai/kimi-k3.1-pro/endpoints)

Decart advertises automatic prefix caching. The benchmark uses best-effort caching
on the existing Guesser prefix and assumes ordinary input pricing for cache writes.
The 1,024-token minimum and five-minute window are benchmark observation settings.
The provider threshold, retention time and realized savings are unverified.

The edition 1.1 opening-turn check returned a valid `ASK` on Decart in 5.957
seconds for $0.0026164. It used 945 input tokens and 233 output tokens, including
187 reasoning tokens. OpenRouter reported zero cache reads and writes. The check
used an 8,192-token output cap and omitted the seed.

Across all 30 scored trials, 499 of 507 Guesser calls reported cache reads,
totaling 476,672 input tokens. The provider reported zero cache-write tokens.
Median Guesser call latency was 3.71 seconds.

Date: 2026-12-04T22:33:12+01:00
Amazon Ergo (`M-0045`) uses `amazon/ergo-1.0` on Amazon Bedrock with high
reasoning and a 32,768-token output cap. OpenRouter advertises strict JSON Schema
and a 131,072-token output limit on both Bedrock endpoints. Neither lists a
provider seed. The route pins Amazon Bedrock with fallbacks disabled.
[OpenRouter endpoint metadata](https://openrouter.ai/api/v1/models/amazon/ergo-1.0/endpoints)

The Guesser uses best-effort automatic prefix caching without explicit checkpoints
or padding. AWS documents automatic caching and a 1,024-token minimum and
30-minute TTL for explicit checkpoints. These are observation settings for the
OpenRouter configuration. Global standard prices are $1 input, $3 output,
$0.03 cache reads, and $1.25 cache writes per million tokens. The US endpoint
lists $1.10 input, $3.30 output, and $0.033 cache reads on OpenRouter. Actual costs
come from provider usage.
[AWS model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0.html)
[AWS prompt caching](https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-caching.html)

The edition 1.1 opening-turn check returned a valid `ASK` on Bedrock in 3.741
seconds for $0.002248. It used 847 input tokens and 467 output tokens, including
439 reasoning tokens. OpenRouter reported zero cache reads and writes. The check
used an 8,192-token output cap and omitted the seed.

During the Ergo run, the Oracle route rejected the strict schema with its
`default` annotation. A synthetic probe without that annotation completed a web
search and reported 1,766 cache-read tokens and 8,028 cache-write tokens. The
adapter now omits default annotations from the provider schema. Required fields,
local validation, and prompt-cache namespaces stay the same. The diagnostic
does not measure the schema change's effect on cache reuse or cost.

The 30 scored rounds in `BX-20261204-B-0003-official-M0045-001` reported
625,273 cached input tokens across 421 of 601 Guesser calls and 50,121 cache-write
tokens. Median Guesser call latency was 3.29 seconds.

Date: 2026-12-12T03:04:44+01:00
GPT-6.3 Astra (`M-0046`) uses `openai/gpt-6.3-astra` pinned to the standard
OpenAI route with high reasoning, strict JSON Schema output, and fallbacks disabled.
OpenRouter lists seed support and a 128,000-token completion limit. The registered
cap is 32,768 tokens. Standard short-context prices per million tokens are $8 input,
$40 output, $0.40 cache reads, and $10 cache writes.
[OpenRouter endpoint metadata](https://openrouter.ai/api/v1/models/openai/gpt-6.3-astra/endpoints)

The configuration uses best-effort automatic prefix caching on the existing stable
prompt without padding. OpenAI documents a 1,024-token prefix minimum and offers
30-minute retention at the listed write price. The benchmark uses 30 minutes as its
observation window. OpenRouter marks implicit caching unsupported on this endpoint.
[OpenAI model documentation](https://developers.openai.com/api/docs/models/gpt-6.3-astra)
[OpenAI prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching)

The edition 1.1 opening-turn check returned a valid `ASK` with finish reason `stop`
on the pinned route in 3.598 seconds. One request cost $0.008552 and used 759 input
and 62 output tokens, including 25 reasoning tokens. It used an 8,192-token output
cap and sent no seed. The request was below the documented prefix minimum and
reported zero cache reads and writes. The record is in
`private/reviews/astra63-benchmark-20261212/smoke.json`.

The 30 scored rounds in `BX-20261212-B-0003-official-M0046-001` reported
266,139 cached input tokens across 200 of 445 Guesser calls and 39,641 cache-write
tokens. Median Guesser call latency was 2.30 seconds. These counts cover the
retained rounds, including the repaired round.

Official configurations use `prompt_cache.policy: required` and must supply a compatible
successful cache-probe artifact before a game manifest can be created. The probe makes two
representative append-only requests and requires a cache creation/read, nonzero cached input
on the second request, exact routing, and a fresh generated response. Experimental
configurations use best-effort caching without this gate.

During an episode, an eligible cache miss within the configured TTL does not alter gameplay,
scoring, or publication eligibility. Short episodes that end before a second eligible request
report `not_applicable`. Every call records input, cache-read, cache-write, output and reasoning
tokens, provider cost/discount, latency, and an estimated cache saving using the pricing frozen
in the model configuration.

No production prompt is padded for caching. The probe uses a representative late-game
transcript solely to test the exact route's capability.

## Evaluation checklist

For each LLM integration:

1. Identify the exact prefix shared by successive calls.
2. Measure prompt tokens with the real provider rather than relying on character estimates.
3. Confirm the selected model's minimum cacheable prefix, retention, write price, and read
   discount.
4. Estimate how many calls reuse the prefix within the retention window.
5. Keep variable input after stable content where the API's prefix semantics permit it.
6. Log cache reads and writes next to input tokens, total cost, and latency.
7. Compare a representative uncached run with a representative cached run.
8. Document the decision, including why caching is disabled when it does not break even.

## Edition launch contracts

On 13 October 2026, edition 1.1 Oracle requests with the normal 51-character namespace
and `-parallel-fast` suffix produced 65-character provider cache keys and HTTP 400 failures
on OpenAI. A bounded diagnostic succeeded with the same route/schema and a shorter key,
reporting one search and $0.00197813 cost. A second request with the normal key failed with
HTTP 400 before generation. Oversized complete namespaces now use a deterministic 64-character
SHA-256 key; keys already within the provider limit retain their original representation.
Role, prompt-version, subject and search-mode inputs remain separated. Prompts, schemas,
routes, search allowance, factual contracts, answer eligibility and Guesser-visible history
are unchanged. Keep automatic prefix caching without padding or response reuse; namespace
representation can affect cache locality, and no net savings are claimed.

Repository-local artifact references may retain operator-created run-directory symlinks to
external storage. The same-execution ASK cache reads those references with its existing
file-fingerprint, integrity, adjudication and compatibility checks. Direct paths outside the
repository and lexical traversal outside it remain rejected. Storage addressing changes no
prompts, cache keys, answer eligibility, visible history, scoring or provider requests. No new
response reuse or cache savings are introduced; this path handling is verified offline.

Official edition 1.1 adds launch checks and provenance without changing prompts, sampling,
sessions or prefix-cache keys. Edition metadata never enters model inputs. Existing prompt
caching and ASK-reuse checks remain; no new response cache or measured savings are introduced.

## Inactive edition 1.2

The [draft backend architecture](edition-1.2-draft.md) retains OpenRouter's configured
prefix-cache policy. Its exact-prefix keys additionally separate edition and role binding;
Guesser keys contain no privileged role configuration. Oracle factual contracts include the
draft role and research settings. Old default configurations omit these new namespace fields,
preserving released hashes and request payloads.

Ollama prefix caching is unmeasured, interactive model caching is outside the benchmark's
control, and deterministic mocks need no cache. None adds padding or response caching.
Record actual reported cache tokens and billing; local hardware and operator costs remain
unknown. Synthetic and interactive executions cannot read or seed factual answer caches.
Fully adjudicated automated reuse still requires the existing explicit policies and compatible
contracts. Local model digests are pinned within an execution; cross-execution cache reuse
also requires compatible model identity and must not assume an unchanged mutable model tag.

Non-standard Guesser startup canaries now hash their role and prompt version into a
64-character cache key. The qualified key previously contained 78 characters and OpenAI
rejected it before generation (`string_above_max_length`). The standard canary key and game
cache keys remain unchanged. The hash preserves separate canary/profile namespaces; prompts,
schemas, sessions, sampling and game behavior do not change. This adds no response reuse,
padding or claimed savings. The Luna direct-Codex experiment retains the rejected startup
attempts in its private cost accounting and uses a fresh execution after this fix.

The `per_subject_history_v1` discovery policy expands benchmark `historical_ask_v1` inputs to
compatible completed games found when each subject starts. It changes discovery timing only:
answer validation, blind projections, factual prompts, role schemas, routes, sessions, prices,
and provider prefix-cache namespaces remain unchanged. Each subject inventory is persisted
before reuse and restored on resume. Explicit history cutoffs and older manifests stay frozen.
Keep automatic exact-prefix caching on misses, without padding or provider response caching.
Hits have zero new adjudicator calls, tokens, searches, cost, and provider latency. Reduced live
traffic may affect prefix reuse; no live savings have been measured for this change. The change
is verified with offline fixtures and independent local processes only.

The benchmark's `same_execution_ask_v1` policy adds fully adjudicated live ASK answers after
each completed scoring-eligible game, for compatible repeats across repetitions in that run.
Resume restores them from verified original trial artifacts. This changes only the versioned
benchmark response-reuse policy; factual prompts, sessions, schemas, route settings, provider
prefix-cache namespaces, and prices remain unchanged. Keep exact-prefix caching on misses,
with no padding or provider response caching. Hits record zero new calls, tokens, searches,
cost and provider latency, with original telemetry retained only as marked source data.
Fewer live requests may reduce prefix reuse opportunities, so measure actual usage; this
offline-verified change makes no measured production saving claim. Old manifests retain their
recorded cache scope. See [ASK cache contracts](oracle-history-cache.md).

The labelled-source-context revision retains the 2,000-character evidence allowance and adds
`kind: source_summary` alongside exact quotations. Its research, Reviewer and Judge versions
are `live-web-oracle-v17-labelled-source-context`, `oracle-reviewer-v12-labelled-source-context`,
and `oracle-judge-v15-labelled-source-context`. The changed research schema, fixed role prefixes,
and labelled numbered evidence change the factual contract and role cache namespaces. Existing
policy hashes and historical quotation serialization are preserved; earlier compatible-profile
answers cannot enter the new contract. Guesser and Validator prefixes remain unchanged.
Keep automatic exact-prefix caching, with no padding or provider response cache. No live
recovery-rate, cost, latency or cache-saving improvement has been measured. Record actual
role-level usage in any later authorized check. Publication carries the label after the run;
it adds no model calls or provider caching. Existing release pins remain unchanged.

Concise missing-search recovery adds `explicit-zero-bounded-format-retry-v1` to the
factual contract. A completed reply with explicit zero search usage may use the existing
single invalid-output retry after route/cache/budget validation. Missing telemetry does not
count as zero. The retry preserves factual inputs and refreshes only the existing question ID;
its search caps use the remaining total allowance. Discarded answers remain private. The
retried reply must itself satisfy the search guard. Prompt prefixes and schemas are unchanged;
retain automatic exact-prefix caching without padding or response reuse, with no claimed
savings. A fresh run and history contract are required; existing results remain immutable.

The concise UNKNOWN-context revision uses `oracle-reviewer-v11-unknown-context` and
`oracle-judge-v14-unknown-context`. Review prompts and schema descriptions explicitly permit
private evidence references explaining UNKNOWN, with the original decision retained. These
versioned prefixes and schemas change the factual contract and isolate earlier ASK answers.
Earlier policy contracts and research/Guesser/Validator prefixes remain unchanged. Keep
automatic exact-prefix caching without padding or response caching; no measured cost or
latency saving is claimed. Private support remains audit-only. Use a fresh execution ID for
any later authorized live run; the stopped run and its failed outcomes stay unchanged.

An explicitly requested experimental repair may instead preserve scored games and record the
new Oracle contract in a signed repair revision. Its replacement history inventory has no
sources, retains the original cutoff, and is pinned for subsequent resumes. Same-episode
reuse remains limited to fully adjudicated compatible answers in the fresh episode. Neither
old answers nor private repair metadata enter new requests. Mixed-contract repaired runs do
not seed historical inventories and are not publication eligible. This exception introduces
no provider response cache or claimed savings.

Bounded no-result recovery adds `known-usage-remaining-allowance-v1` to the concise factual
contract's search-budget policy. A retry requires explicit search accounting and the intended
route, preserves all messages, and reduces both provider search caps. This can change the
tool prefix; retain automatic exact-prefix caching without padding or response reuse. Costs
include discarded attempts, and savings remain unmeasured. Standard contracts are unchanged.

The search allowance revision uses `live-web-oracle-v16-search-headroom`. The Oracle prompt
requests `research_query_target` queries (default 3); API limits and local validation derive
their ceiling by adding two. Both values enter the factual-answer contract. Non-default
targets change the rendered research prefix, while the derived tool and response-schema
limits also change the provider prefix. Retries use only the remaining total allowance.
Keep automatic prefix caching, role isolation, and existing route prices without padding or
response caching. Reviewer/Judge prompts and Guesser-visible tokens are unchanged. Existing
metrics retain all actual search use and billing, including bonus calls. This change has
offline validation; it makes no measured claim that extra search cost is offset by avoided
failed games. New executions and compatible ASK-cache inventories require the revised contract.

The scope revision uses `live-web-oracle-v15-property-scope`,
`oracle-reviewer-v10-property-scope`, and `oracle-judge-v13-property-scope`. All three roles distinguish
the named object from its constituent material, preserve each branch of OR/AND, and retain
the question's quantifiers and ordinary scope, including physical state versus shape and
strength. Research-outcome labels in the prefix derive from the schema's enum. The shared fixed prefix is longer; models,
routes, tool budgets, cache namespaces, and configured pricing are unchanged. Keep automatic
prefix caching without padding or response caching. The prompt versions and
`oracle-factual-answer-v4-bounded-format-retry` separate prior ASK contracts. A research format
retry may reuse only exact prefix computation, with its remaining search allowance reflected
in both provider tool-limit fields. Measure fresh role-level usage before claiming any saving.

The `concise_knowledge_v1` policy changes primary/review/Judge prompts, output schemas, and
server-tool limits. New role-specific versions and the factual-contract hash separate it
from earlier policies. The original three-search controls are part of the provider-rendered tool
prefix; bounded retries can use a smaller remaining limit and therefore a different prefix.
Keep automatic prefix caching without padding, explicit storage, or response caching.
Shorter prompts may fall below existing route thresholds; no cache savings are claimed.
Models, routes, and configured pricing remain unchanged. Measure cache reads/writes, actual
billing, and latency with fresh route checks/canaries before the next authorized paid launch.
Decision basis/statements are output/audit data, never later request prefixes. Historical ASK
reuse retains them only with the original fully adjudicated result and compatible contract;
`bounded_unknown` does not seed historical or same-episode reuse.


The `question-id-v1` policy appends an eight-character random ID after the complete Oracle or
Reviewer factual input and changes that ID on a bounded format retry. Fixed policy, subject,
question, evidence, tools, and output schema stay ahead of the changing tail. Existing automatic
prefix caching, role/session namespaces, routes, prices, and thresholds remain configured;
transport retries retain the entire payload including the ID. The metadata instruction and
ID add a small input cost and prevent a complete identical prefix on a format retry. No padding,
response caching, discount, recovery-rate improvement, or net saving is claimed. Measure actual
role-level tokens, cache reads/writes, latency, cost, and format recovery before assessing the
effect. This change has offline validation only. Its version and fixed metadata contract enter
the factual-contract hash, preventing earlier ASK answers from seeding revised executions.
Random IDs are excluded from that deterministic hash and from logical prompt hashes, and are
retained only in privileged actual-request traces. Judge, Guesser, and Validator requests are
unchanged by this policy.

The qualified evidence-context research revision uses primary
`live-web-oracle-v12-evidence-context` and recovery
`live-web-oracle-recovery-v5-evidence-context`. Their fixed extraction instructions request
enough relevant context to assess the claim within the existing excerpt bounds. Only research
prefixes change. Existing role/session namespaces and automatic prompt caching remain; no
padding or response caching is added. The complete factual-contract hash changes, so earlier
ASK evidence packages cannot seed the new execution. Guesser and Validator prefixes remain
unchanged. Longer evidence can increase Reviewer/Judge input cost and change their cache reuse;
measure actual role-level tokens, cache reads/writes, latency and cost in the controlled check
and new run, and do not assume a discount or an accuracy gain from length alone.

A bounded local check on 7 September 2026 made six complete research requests with this
revision and four controlled blind-review requests. The research pipelines reported a total
cost of $0.10561018, including 123,199 cached input tokens and zero cache-write tokens; the
controlled requests cost $0.030327. These cache reads include research tool-loop prefixes and
do not isolate the effect of the extraction change. Reviewer and Judge reads were zero in this
check. Keep automatic caching without padding. The small check does not establish a net saving
or resolve every evidence-coverage concern; its detailed artifacts remain private.

The benchmark supports the user-authorized `historical_ask_v1`, `same_episode_ask_v1`, and
`same_execution_ask_v1` exceptions described in
[Historical Oracle answers](oracle-history-cache.md). New benchmark executions lazily load
compatible, integrity-checked completed ASK answers with original evidence and explicit source
provenance. Dated assessments below describe their original fresh-call policies and recorded
route pricing, not a live price guarantee. Immutable run configurations retain their original
estimates; reassess the exact route before a new paid launch. Provider
response caching, Guesser response reuse, Validator response reuse, and standalone answer
caching remain prohibited. Cache misses keep the existing provider prefix-cache settings;
cache hits make no provider call and do not claim provider prefix-cache savings.

B-0003 uses distinct qualified_v1 prompt versions and schemas in the existing isolated
prefix-cache namespaces. Standard wire schemas remain unchanged. Its prompt revision adds no
separate response cache or presumed savings. See [Five-answer experiment](five-answer-experiment.md).

The opt-in `judge_stable_knowledge_v1` adjudication policy changes the Judge prefix and output
schema only. Its prompt version is `oracle-evidence-judge-v10-stable-knowledge`; the existing
role/version/subject derivation separates its prefix-cache key from the evidence-only Judge.
The structured Judge startup canary also separates the revised policy's cache namespace.
Reviewer, research, recovery, Guesser, and Validator prefixes and schemas stay unchanged.
The new policy is recorded in immutable Oracle configuration, not in blind factual inputs or
Guesser history. Keep automatic prefix caching without padding, response reuse, or shared
sessions. The changed prefix and schema require fresh route measurements before claiming cache
eligibility or savings. Record actual cache reads/writes, latency, and billed cost in audits.

The local Judge policy audit on 6 September 2026 made 24 no-web
Judge calls across the historical, first revised, and final prefixes. All resolved to
`anthropic/claude-opus-5` on Claude Platform on AWS. The reported total cost was $0.368390,
including $0.134025 for the eight final-prefix calls. All calls reported zero cache reads and
writes. This verifies the final schema on that resolved route but does not establish prefix
reuse or a cache discount. Keep automatic best-effort caching with no padding.
The supporting audit is private; these aggregate measurements are its public summary.

The generic five-answer revision changes the fixed text for Guesser, primary research,
recovery, Reviewer, and Judge. Each changed role has a new prompt version in its existing cache
key. Subject, question, and evidence remain in their existing permitted projections after the
fixed prefix; no category-specific prefix or shared role session is added. Keep the configured
automatic prefix-cache controls, thresholds, and prices until a fresh route assessment before
a paid launch. Changed lengths may affect eligibility. No padding, response reuse, or measured
savings are claimed; this revision has only local validation.

## Provider references

- [OpenAI prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching)
- [OpenRouter prompt caching and sticky routing](https://openrouter.ai/docs/guides/best-practices/prompt-caching)
- [OpenRouter response caching](https://openrouter.ai/docs/guides/features/response-caching)

## Dated-run publication

The dated-run history and exact-run comparison views read completed artifacts and already-public website data only. They add no LLM calls, prompt changes, provider or application response caching, or answer reuse. Browser publication-data caching retains execution identities; selecting another date cannot reuse another run's score, cost, timing or transcript. Existing role-specific prompt-cache policies and benchmark ASK inventories remain unchanged.
