# Deep20Bench Edition 1.1

- Edition: `1.1` / `qualified-core-v1`
- Comparison classification: `standard`
- Explicit overrides: none
- Comparison contract: `2fa8c6bfffe0cf577cb6e97e8842a6c225d9b35b9ee22fa5a12461b2bc26fd5a`
- Execution: `BX-20261201-B-0003-official-M0044-001`
- Benchmark: `B-0003`
- Model: `M-0044` - Kimi K3.1 Pro (high)
- Exact route: `moonshotai/kimi-k3.1-pro`
- Execution commits: `e0c007c6a42c982dbc731ae8e65fa899c8d5fa7e`
- Status: completed
- Success rate: 100.0%
- Median counted questions: 12
- Subjects: 10
- Iterations per subject: 3
- Trials: 30 successful / 30 scoring-eligible / 30 scheduled
- Completeness: 30/30 scheduled trials scoring-eligible
- Infrastructure failures: 0
- Recovery: 21 recovered calls / 30 retried calls / 9 exhausted
- Output-contract reliability: `clean` · compliance `100.0%` · 0 violation(s) across 0 trial(s) · 0 counted-turn penalties
- Oracle quality control: 323 reviewed · agreement `93.2%` · 22 disagreement(s) / 22 Judge call(s) · 17 Oracle answer(s) changed (`77.3%`) · QC cost `0.9157` USD
- Oracle disagreement by question type: `negation` 1/1 (`100.0%`) · `other` 20/309 (`6.5%`) · `temporal_comparison` 1/13 (`7.7%`)
- Terminal failure codes: none
- Average cost per terminal run (USD): Guesser `0.0465` · Oracle `0.0674` · Verifier `0.0002` · Total `0.1141`
- Superseded infrastructure attempts: 9 across 9 trial(s) · cost `0.4299` USD
- Total execution cost (USD): `3.8542`
- Files: [raw summary](summary.yml) · [full typed result](result.yml) · [live state](state.yml)

## Overall metrics

| Metric | Median | Mean | Range |
|---|---:|---:|---:|
| Questions (eligible) | 12 | 15.9 | 7–29 |
| Questions (successful) | 12 | 15.9 | 7–29 |
| Guesser cost (USD) | 0.0280 | 0.0465 | 0.0132–0.1632 |
| Oracle cost (USD) | 0.0511 | 0.0674 | 0.0082–0.1821 |
| Verifier cost (USD) | 0.0002 | 0.0002 | 0.0002–0.0009 |
| Terminal-attempt cost (USD) | 0.0748 | 0.1141 | 0.0229–0.2813 |
| Tokens | 117858.5 | 165143.4 | 34513–372267 |
| LLM latency (ms) | 163687.5 | 219659.83 | 56475–676274 |
| Trial duration (s) | 163.9 | 219.9 | 56.6–676.4 |

## Subjects

| Subject | ID | Trials | Success rate | Contract compliance | Violations | Median questions | Mean cost (USD) | Files |
|---|---|---:|---:|---:|---:|---:|---:|---|
| [Albert Einstein](subjects/T-0001/summary.md) | `T-0001` | 3 | 100.0% | 100.0% (clean) | 0 | 11 | 0.0445 | [report](subjects/T-0001/summary.md) · [raw](subjects/T-0001/result.yml) |
| [Albert Schweitzer](subjects/T-0002/summary.md) | `T-0002` | 3 | 100.0% | 100.0% (clean) | 0 | 22 | 0.1864 | [report](subjects/T-0002/summary.md) · [raw](subjects/T-0002/result.yml) |
| [Garfield](subjects/T-0004/summary.md) | `T-0004` | 3 | 100.0% | 100.0% (clean) | 0 | 9 | 0.0489 | [report](subjects/T-0004/summary.md) · [raw](subjects/T-0004/result.yml) |
| [Achilles](subjects/T-0005/summary.md) | `T-0005` | 3 | 100.0% | 100.0% (clean) | 0 | 7 | 0.0383 | [report](subjects/T-0005/summary.md) · [raw](subjects/T-0005/result.yml) |
| [Genghis Khan](subjects/T-0006/summary.md) | `T-0006` | 3 | 100.0% | 100.0% (clean) | 0 | 10 | 0.0553 | [report](subjects/T-0006/summary.md) · [raw](subjects/T-0006/result.yml) |
| [Bike pump](subjects/T-0008/summary.md) | `T-0008` | 3 | 100.0% | 100.0% (clean) | 0 | 29 | 0.2262 | [report](subjects/T-0008/summary.md) · [raw](subjects/T-0008/result.yml) |
| [Spider web](subjects/T-0009/summary.md) | `T-0009` | 3 | 100.0% | 100.0% (clean) | 0 | 13 | 0.1019 | [report](subjects/T-0009/summary.md) · [raw](subjects/T-0009/result.yml) |
| [Eyebrow](subjects/T-0010/summary.md) | `T-0010` | 3 | 100.0% | 100.0% (clean) | 0 | 17 | 0.1533 | [report](subjects/T-0010/summary.md) · [raw](subjects/T-0010/result.yml) |
| [Moon](subjects/T-0011/summary.md) | `T-0011` | 3 | 100.0% | 100.0% (clean) | 0 | 10 | 0.0403 | [report](subjects/T-0011/summary.md) · [raw](subjects/T-0011/result.yml) |
| [Door handle](subjects/T-0012/summary.md) | `T-0012` | 3 | 100.0% | 100.0% (clean) | 0 | 26 | 0.2463 | [report](subjects/T-0012/summary.md) · [raw](subjects/T-0012/result.yml) |

Each subject report links to every individual typed trial result.
