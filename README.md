# OADE-NSGA-II

**English** | [Tiếng Việt](README.vi.md)

OADE-NSGA-II is a multi-objective optimizer that combines differential evolution and simulated binary crossover with NSGA-II survival. A Python implementation and optional Rust acceleration are available.

## Benchmark results

All runs used a budget of 20,000 objective evaluations. Lower inverted generational distance (IGD) and higher hypervolume (HV) indicate better results.

| Benchmark | Result |
|---|---|
| [ZDT](docs/reports/zdt_comparison.md) · 2 objectives | OADE-GapSearch had the lowest mean IGD and highest mean HV on all five tested problems against NSGA-II and pre-integration OADE. |
| [DTLZ1–7](docs/reports/dtlz_comparison.md) · 2 objectives | OADE-GapSearch had the lowest mean IGD on all seven problems and the highest mean HV on six. NSDE had the highest mean HV on DTLZ4. |
| [DTLZ1–7](docs/reports/dtlz_comparison.md) · 3 objectives | GapSearch led in mean HV on all seven problems. Against standard OADE, paired tests favored GapSearch on six problems for HV and four for IGD. |
| [DTLZ1–7](docs/reports/dtlz_comparison.md) · 5 objectives | With the original objective coordinates, OADE-GapSearch achieved the lowest mean IGD and highest mean HV among the four solvers on all seven problems. |

The five-objective sensitivity study found significant degradation in 12 of 14 problem–metric pairs under translation and 8 under objective-specific scaling.

## Algorithms

- [OADE-NSGA-II](docs/protocols/oade_implementations.md#oade-nsga-ii-gốc) · [OADE-GapSearch](docs/protocols/oade_implementations.md#oade-gapsearch)
- [Baseline algorithms, implementations and papers](docs/protocols/baselines.md)

Reuse requires prior written permission and a citation identifying the version used. See [terms and suggested citation](LICENSE).
