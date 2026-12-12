# Deep20Bench Edition 1.1

- Edition: `1.1` / `qualified-core-v1`
- Comparison classification: `standard`
- Explicit overrides: none
- Comparison contract: `2fa8c6bfffe0cf577cb6e97e8842a6c225d9b35b9ee22fa5a12461b2bc26fd5a`
- Execution: `BX-20261212-B-0003-official-M0046-001`
- Benchmark: `B-0003`
- Model: `M-0046` - GPT-6.3 Astra (high)
- Exact route: `openai/gpt-6.3-astra`
- Execution commits: `84951cf77c2dc2ff472c106a55ee785cfd1ae5c0`
- Status: completed
- Success rate: 100.0%
- Median counted questions: 10.5
- Subjects: 10
- Iterations per subject: 3
- Trials: 30 successful / 30 scoring-eligible / 30 scheduled
- Completeness: 30/30 scheduled trials scoring-eligible
- Infrastructure failures: 0
- Recovery: 1 recovered calls / 2 retried calls / 1 exhausted
- Output-contract reliability: `clean` · compliance `100.0%` · 0 violation(s) across 0 trial(s) · 0 counted-turn penalties
- Oracle quality control: 260 reviewed · agreement `92.7%` · 19 disagreement(s) / 19 Judge call(s) · 13 Oracle answer(s) changed (`68.4%`) · QC cost `0.7638` USD
- Oracle disagreement by question type: `negation` 0/3 (`0.0%`) · `other` 19/249 (`7.6%`) · `quantitative_comparison` 0/1 (`0.0%`) · `temporal_comparison` 0/7 (`0.0%`)
- Terminal failure codes: none
- Average cost per terminal run (USD): Guesser `0.1035` · Oracle `0.0583` · Verifier `0.0002` · Total `0.1621`
- Superseded infrastructure attempts: 1 across 1 trial(s) · cost `0.0893` USD
- Total execution cost (USD): `4.9515`
- Files: [raw summary](summary.yml) · [full typed result](result.yml) · [live state](state.yml)

## Overall metrics

| Metric | Median | Mean | Range |
|---|---:|---:|---:|
| Questions (eligible) | 10.5 | 13.83 | 7–32 |
| Questions (successful) | 10.5 | 13.83 | 7–32 |
| Guesser cost (USD) | 0.0827 | 0.1035 | 0.0746–0.1878 |
| Oracle cost (USD) | 0.0248 | 0.0583 | 0.0043–0.2953 |
| Verifier cost (USD) | 0.0002 | 0.0002 | 0.0002–0.0006 |
| Terminal-attempt cost (USD) | 0.1067 | 0.1621 | 0.0825–0.4791 |
| Tokens | 81512 | 147076.7 | 21323–576533 |
| LLM latency (ms) | 61227 | 118669.37 | 27140–423450 |
| Trial duration (s) | 61.4 | 118.9 | 27.2–424.3 |

## Subjects

| Subject | ID | Trials | Success rate | Contract compliance | Violations | Median questions | Mean cost (USD) | Files |
|---|---|---:|---:|---:|---:|---:|---:|---|
| [Albert Einstein](subjects/T-0001/summary.md) | `T-0001` | 3 | 100.0% | 100.0% (clean) | 0 | 10 | 0.0996 | [report](subjects/T-0001/summary.md) · [raw](subjects/T-0001/result.yml) |
| [Albert Schweitzer](subjects/T-0002/summary.md) | `T-0002` | 3 | 100.0% | 100.0% (clean) | 0 | 24 | 0.2493 | [report](subjects/T-0002/summary.md) · [raw](subjects/T-0002/result.yml) |
| [Garfield](subjects/T-0004/summary.md) | `T-0004` | 3 | 100.0% | 100.0% (clean) | 0 | 9 | 0.0879 | [report](subjects/T-0004/summary.md) · [raw](subjects/T-0004/result.yml) |
| [Achilles](subjects/T-0005/summary.md) | `T-0005` | 3 | 100.0% | 100.0% (clean) | 0 | 7 | 0.1005 | [report](subjects/T-0005/summary.md) · [raw](subjects/T-0005/result.yml) |
| [Genghis Khan](subjects/T-0006/summary.md) | `T-0006` | 3 | 100.0% | 100.0% (clean) | 0 | 8 | 0.0932 | [report](subjects/T-0006/summary.md) · [raw](subjects/T-0006/result.yml) |
| [Bike pump](subjects/T-0008/summary.md) | `T-0008` | 3 | 100.0% | 100.0% (clean) | 0 | 22 | 0.3218 | [report](subjects/T-0008/summary.md) · [raw](subjects/T-0008/result.yml) |
| [Spider web](subjects/T-0009/summary.md) | `T-0009` | 3 | 100.0% | 100.0% (clean) | 0 | 16 | 0.2293 | [report](subjects/T-0009/summary.md) · [raw](subjects/T-0009/result.yml) |
| [Eyebrow](subjects/T-0010/summary.md) | `T-0010` | 3 | 100.0% | 100.0% (clean) | 0 | 11 | 0.1202 | [report](subjects/T-0010/summary.md) · [raw](subjects/T-0010/result.yml) |
| [Moon](subjects/T-0011/summary.md) | `T-0011` | 3 | 100.0% | 100.0% (clean) | 0 | 9 | 0.0952 | [report](subjects/T-0011/summary.md) · [raw](subjects/T-0011/result.yml) |
| [Door handle](subjects/T-0012/summary.md) | `T-0012` | 3 | 100.0% | 100.0% (clean) | 0 | 20 | 0.2238 | [report](subjects/T-0012/summary.md) · [raw](subjects/T-0012/result.yml) |

Each subject report links to every individual typed trial result.
