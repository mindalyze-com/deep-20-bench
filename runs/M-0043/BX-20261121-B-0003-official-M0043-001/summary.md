# Deep20Bench Edition 1.1

- Edition: `1.1` / `qualified-core-v1`
- Comparison classification: `standard`
- Explicit overrides: none
- Comparison contract: `2fa8c6bfffe0cf577cb6e97e8842a6c225d9b35b9ee22fa5a12461b2bc26fd5a`
- Execution: `BX-20261121-B-0003-official-M0043-001`
- Benchmark: `B-0003`
- Model: `M-0043` - GPT-6.2 Astra (high)
- Exact route: `openai/gpt-6.2-astra`
- Execution commits: `e0c007c6a42c982dbc731ae8e65fa899c8d5fa7e`
- Status: completed
- Success rate: 100.0%
- Median counted questions: 11
- Subjects: 10
- Iterations per subject: 3
- Trials: 30 successful / 30 scoring-eligible / 30 scheduled
- Completeness: 30/30 scheduled trials scoring-eligible
- Infrastructure failures: 0
- Recovery: 2 recovered calls / 2 retried calls / 0 exhausted
- Output-contract reliability: `clean` · compliance `100.0%` · 0 violation(s) across 0 trial(s) · 0 counted-turn penalties
- Oracle quality control: 320 reviewed · agreement `91.9%` · 26 disagreement(s) / 26 Judge call(s) · 18 Oracle answer(s) changed (`69.2%`) · QC cost `1.0082` USD
- Oracle disagreement by question type: `negation` 0/2 (`0.0%`) · `other` 23/307 (`7.5%`) · `quantitative_comparison` 0/1 (`0.0%`) · `temporal_comparison` 3/10 (`30.0%`)
- Terminal failure codes: none
- Average cost per terminal run (USD): Guesser `0.1102` · Oracle `0.0722` · Verifier `0.0002` · Total `0.1826`
- Superseded infrastructure attempts: 0 across 0 trial(s) · cost `0.0000` USD
- Total execution cost (USD): `5.4792`
- Files: [raw summary](summary.yml) · [full typed result](result.yml) · [live state](state.yml)

## Overall metrics

| Metric | Median | Mean | Range |
|---|---:|---:|---:|
| Questions (eligible) | 11 | 14.57 | 7–40 |
| Questions (successful) | 11 | 14.57 | 7–40 |
| Guesser cost (USD) | 0.0848 | 0.1102 | 0.0729–0.3428 |
| Oracle cost (USD) | 0.0314 | 0.0722 | 0.0135–0.2644 |
| Verifier cost (USD) | 0.0002 | 0.0002 | 0.0002–0.0005 |
| Terminal-attempt cost (USD) | 0.1159 | 0.1826 | 0.0888–0.6074 |
| Tokens | 86555.5 | 160869.63 | 43899–595521 |
| LLM latency (ms) | 89679.5 | 169406.23 | 53718–689158 |
| Trial duration (s) | 89.8 | 169.6 | 53.8–689.8 |

## Subjects

| Subject | ID | Trials | Success rate | Contract compliance | Violations | Median questions | Mean cost (USD) | Files |
|---|---|---:|---:|---:|---:|---:|---:|---|
| [Albert Einstein](subjects/T-0001/summary.md) | `T-0001` | 3 | 100.0% | 100.0% (clean) | 0 | 10 | 0.1142 | [report](subjects/T-0001/summary.md) · [raw](subjects/T-0001/result.yml) |
| [Albert Schweitzer](subjects/T-0002/summary.md) | `T-0002` | 3 | 100.0% | 100.0% (clean) | 0 | 17 | 0.2106 | [report](subjects/T-0002/summary.md) · [raw](subjects/T-0002/result.yml) |
| [Garfield](subjects/T-0004/summary.md) | `T-0004` | 3 | 100.0% | 100.0% (clean) | 0 | 8 | 0.1059 | [report](subjects/T-0004/summary.md) · [raw](subjects/T-0004/result.yml) |
| [Achilles](subjects/T-0005/summary.md) | `T-0005` | 3 | 100.0% | 100.0% (clean) | 0 | 7 | 0.1033 | [report](subjects/T-0005/summary.md) · [raw](subjects/T-0005/result.yml) |
| [Genghis Khan](subjects/T-0006/summary.md) | `T-0006` | 3 | 100.0% | 100.0% (clean) | 0 | 9 | 0.0990 | [report](subjects/T-0006/summary.md) · [raw](subjects/T-0006/result.yml) |
| [Bike pump](subjects/T-0008/summary.md) | `T-0008` | 3 | 100.0% | 100.0% (clean) | 0 | 35 | 0.4645 | [report](subjects/T-0008/summary.md) · [raw](subjects/T-0008/result.yml) |
| [Spider web](subjects/T-0009/summary.md) | `T-0009` | 3 | 100.0% | 100.0% (clean) | 0 | 17 | 0.2244 | [report](subjects/T-0009/summary.md) · [raw](subjects/T-0009/result.yml) |
| [Eyebrow](subjects/T-0010/summary.md) | `T-0010` | 3 | 100.0% | 100.0% (clean) | 0 | 11 | 0.1062 | [report](subjects/T-0010/summary.md) · [raw](subjects/T-0010/result.yml) |
| [Moon](subjects/T-0011/summary.md) | `T-0011` | 3 | 100.0% | 100.0% (clean) | 0 | 11 | 0.1052 | [report](subjects/T-0011/summary.md) · [raw](subjects/T-0011/result.yml) |
| [Door handle](subjects/T-0012/summary.md) | `T-0012` | 3 | 100.0% | 100.0% (clean) | 0 | 24 | 0.2931 | [report](subjects/T-0012/summary.md) · [raw](subjects/T-0012/result.yml) |

Each subject report links to every individual typed trial result.
