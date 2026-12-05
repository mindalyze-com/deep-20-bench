---
name: deep20-model-benchmark
description: Add or reuse an OpenRouter model in Deep20Bench, smoke-test its Guesser route, run and monitor the official benchmark, and write the result's public news entry. Use for adding, testing, benchmarking, or monitoring a model in Deep20Bench.
---

# Deep20 model benchmark

Work in the selected Deep20Bench checkout. Follow its AGENTS.md and preserve Guesser isolation. Keep run results in the repository's normal run tree and diagnostics and reports in ignored `private/reviews/`.

## Select the model and scope

- Resolve the request against `config/models.yaml` first. Report the existing M-ID, model slug, provider, and reasoning level when found. Reuse the matching registration. A separately requested route or reasoning level can qualify for its own configuration.
- Respect the requested scope. A check is offline or public metadata only. Add and smoke-test requests authorize the smoke test only. A full workflow authorizes the requested model's smoke test, one benchmark with startup checks, 10-minute monitoring, and one bounded repair pass for eligible infrastructure failures. Reuse a passing smoke test for the same route, profile, and request contract when it is still current. Respect any different interval or spending limit.
- Read `config/editions.yaml` and the selected edition profile. Use the current official edition by default. Preserve its full schedule, seed, question limit and adjudicators. Treat deliberate contract overrides as variants.

## Add and smoke-test

1. Read the architecture, Guesser output contract, LLM caching documentation, and benchmark README. Read game and Oracle usage before live execution.
2. Verify the exact OpenRouter slug and active provider with current endpoint metadata. Check reasoning, strict structured output, seed, output allowance, and route prices. A missing endpoint on one provider establishes absence only there. Report absence when the requested model has no suitable route.
3. For a missing configuration, allocate an unused M-ID and extend the closest catalog entry. Prefer the comparable model's reasoning level and an exact pinned provider with fallbacks disabled. Record dated route pricing and the prefix-caching decision in `documentation/llm-caching.md`. Distinguish documented thresholds, observation windows, and measured behavior.
4. Run focused catalog, preflight, and canary tests offline. For the authorized live smoke test, use the existing single opening-turn Guesser canary with the selected profile. Bound requests and output allowance. Keep the evidence private and record the resolved route, typed action validity, finish reason, tokens, cache observations, cost, and latency. Seed support from metadata is separate from a canary that sends no seed.
5. A passing route and structured action check gates the full run. Stop after smoke testing when that is the requested scope.

## Launch and monitor

Preview `deep20 benchmark run --edition EDITION --model MODEL --run-id RUN --dry-run` using a fresh execution ID. Verify the plan before spending.

On macOS start the benchmark in detached `screen` with a one-shot launcher using `nohup /usr/bin/caffeinate -i ... </dev/null >>run.log 2>&1 &`. Record the waited PID, launcher and actual benchmark/caffeinate identities, start time, finish time, and exit status. Verify their commands and parentage, startup checks, manifest, and first resolved turn. Keep the launch detached from the Codex tool session.

Create or update the run's thread heartbeat with `automation_update`. Reuse a matching heartbeat and retain its exact ID. Include the absolute checkout and skill paths, edition, model and run IDs, launcher and process identities, logs, baseline, report destination, periodic report requirements, repair limit and cleanup condition. Confirm the schedule was created. Follow [monitoring, ranking and repair](references/monitor-and-repair.md) for each check-in and final validation.

## Write the result news

Once the official run is verified and every scheduled round is scored, add one dated news entry for the result to `source/publication/site/src/views/StoryView.vue`. Read `source/publication/README.md` and `documentation/homepage-creation.md` first. Lead with the question score, then give the round count and one or two verified comparisons. Use the recorded edition and model ID for the results link. Keep existing news and update any affected news test expectations.

Use the public edition leaderboard as the source for every article's rank and model count. For a new result, check the generated leaderboard and rendered Results page for the proposed release, including the official confidence-interval tie-break. Check the live Results page after an authorized deployment. Matched monitoring ranks are for the private report. If the public placement is still pending, leave it out of the draft.

When the user requests publication, add the model to the edition's publication roster as needed and run and verify the local `deep20-publication build`. Follow `AGENTS.md` for the local commit and the single approval immediately before the GitHub push.
