# Deep20Bench Edition 1.1

- Edition: `1.1` / `qualified-core-v1`
- Comparison classification: `standard`
- Explicit overrides: none
- Comparison contract: `2fa8c6bfffe0cf577cb6e97e8842a6c225d9b35b9ee22fa5a12461b2bc26fd5a`
- Execution: `BX-20261204-B-0003-official-M0045-001`
- Benchmark: `B-0003`
- Model: `M-0045` - Amazon Ergo (high)
- Exact route: `amazon/ergo-1.0`
- Execution commits: `e0c007c6a42c982dbc731ae8e65fa899c8d5fa7e`
- Status: completed
- Success rate: 90.0%
- Median counted questions: 14.5
- Subjects: 10
- Iterations per subject: 3
- Trials: 27 successful / 30 scoring-eligible / 30 scheduled
- Completeness: 30/30 scheduled trials scoring-eligible
- Infrastructure failures: 0
- Recovery: 3 recovered calls / 4 retried calls / 7 exhausted
- Output-contract reliability: `breached` · compliance `99.0%` · 6 violation(s) across 1 trial(s) · 6 counted-turn penalties
- Oracle quality control: 433 reviewed · agreement `95.2%` · 21 disagreement(s) / 21 Judge call(s) · 13 Oracle answer(s) changed (`61.9%`) · QC cost `1.0433` USD
- Oracle disagreement by question type: `negation` 0/5 (`0.0%`) · `other` 20/414 (`4.8%`) · `temporal_comparison` 1/14 (`7.1%`)
- Terminal failure codes: none
- Average cost per terminal run (USD): Guesser `0.0953` · Oracle `0.0907` · Verifier `0.0003` · Total `0.1863`
- Superseded infrastructure attempts: 6 across 6 trial(s) · cost `0.1839` USD
- Total execution cost (USD): `5.7719`
- Files: [raw summary](summary.yml) · [full typed result](result.yml) · [live state](state.yml)

## Overall metrics

| Metric | Median | Mean | Range |
|---|---:|---:|---:|
| Questions (eligible) | 14.5 | 19.03 | 7–40 |
| Questions (successful) | 14 | 16.7 | 7–35 |
| Guesser cost (USD) | 0.0325 | 0.0953 | 0.0125–0.7887 |
| Oracle cost (USD) | 0.0708 | 0.0907 | 0.0166–0.2537 |
| Verifier cost (USD) | 0.0002 | 0.0003 | 0.0002–0.0006 |
| Terminal-attempt cost (USD) | 0.1031 | 0.1863 | 0.0298–0.9808 |
| Tokens | 207833 | 277608.2 | 57448–789123 |
| LLM latency (ms) | 155944.5 | 254442.9 | 49904–942910 |
| Trial duration (s) | 156.2 | 254.8 | 50.0–943.4 |

## Subjects

| Subject | ID | Trials | Success rate | Contract compliance | Violations | Median questions | Mean cost (USD) | Files |
|---|---|---:|---:|---:|---:|---:|---:|---|
| [Albert Einstein](subjects/T-0001/summary.md) | `T-0001` | 3 | 100.0% | 100.0% (clean) | 0 | 14 | 0.0607 | [report](subjects/T-0001/summary.md) · [raw](subjects/T-0001/result.yml) |
| [Albert Schweitzer](subjects/T-0002/summary.md) | `T-0002` | 3 | 100.0% | 92.2% (breached) | 6 | 23 | 0.4650 | [report](subjects/T-0002/summary.md) · [raw](subjects/T-0002/result.yml) |
| [Garfield](subjects/T-0004/summary.md) | `T-0004` | 3 | 100.0% | 100.0% (clean) | 0 | 12 | 0.0747 | [report](subjects/T-0004/summary.md) · [raw](subjects/T-0004/result.yml) |
| [Achilles](subjects/T-0005/summary.md) | `T-0005` | 3 | 100.0% | 100.0% (clean) | 0 | 7 | 0.0520 | [report](subjects/T-0005/summary.md) · [raw](subjects/T-0005/result.yml) |
| [Genghis Khan](subjects/T-0006/summary.md) | `T-0006` | 3 | 100.0% | 100.0% (clean) | 0 | 10 | 0.0421 | [report](subjects/T-0006/summary.md) · [raw](subjects/T-0006/result.yml) |
| [Bike pump](subjects/T-0008/summary.md) | `T-0008` | 3 | 33.3% | 100.0% (clean) | 0 | 40 | 0.4547 | [report](subjects/T-0008/summary.md) · [raw](subjects/T-0008/result.yml) |
| [Spider web](subjects/T-0009/summary.md) | `T-0009` | 3 | 100.0% | 100.0% (clean) | 0 | 21 | 0.1344 | [report](subjects/T-0009/summary.md) · [raw](subjects/T-0009/result.yml) |
| [Eyebrow](subjects/T-0010/summary.md) | `T-0010` | 3 | 66.7% | 100.0% (clean) | 0 | 22 | 0.2452 | [report](subjects/T-0010/summary.md) · [raw](subjects/T-0010/result.yml) |
| [Moon](subjects/T-0011/summary.md) | `T-0011` | 3 | 100.0% | 100.0% (clean) | 0 | 12 | 0.0694 | [report](subjects/T-0011/summary.md) · [raw](subjects/T-0011/result.yml) |
| [Door handle](subjects/T-0012/summary.md) | `T-0012` | 3 | 100.0% | 100.0% (clean) | 0 | 22 | 0.2645 | [report](subjects/T-0012/summary.md) · [raw](subjects/T-0012/result.yml) |

Each subject report links to every individual typed trial result.
