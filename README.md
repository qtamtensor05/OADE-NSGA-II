# OADE-NSGA-II

**English** | [Tiếng Việt](README.vi.md)

OADE-NSGA-II is a multi-objective optimizer that combines differential evolution and simulated binary crossover with NSGA-II survival. A Python implementation and optional Rust acceleration are available.

## Benchmark results

All runs used a budget of 20,000 objective evaluations. Lower inverted generational distance (IGD) and higher hypervolume (HV) indicate better results.

| Benchmark | Result |
|---|---|
| ZDT · 2 objectives | OADE had the best mean IGD and HV on ZDT1, ZDT2, ZDT3 and ZDT6. NSGA-II led on ZDT4. Across five baselines, 44 of 50 comparisons significantly favored OADE after Holm correction. The other six were inconclusive (899/900 valid runs). |
| DTLZ1–7 · 2 objectives | Each baseline (GDE3 and NSDE) achieved significantly higher HV than OADE on four of seven problems. OADE led each baseline on one. |
| DTLZ1–7 · 3 objectives | Against each baseline, OADE won two IGD comparisons and lost three. Five of seven HV comparisons per baseline were inconclusive. |
| DTLZ1–7 · 5 objectives | OADE achieved significantly lower IGD than both baselines on all seven problems and higher HV on five. The other two HV comparisons per baseline were inconclusive. |

The DTLZ study had 1,259 valid runs out of 1,260. The ZDT advantage depends on the problem geometry. Moving the optimum into the interior reversed the IGD ranking against NSGA-II on ZDT1–3.

### ZDT

Values are means over valid runs. Bold marks the best mean in each row.

**IGD ↓**

| Problem | NSGA-II | D-NSGA-II | CGDE-NSGA-II | GDE3 | NSDE | OADE-NSGA-II |
|---|---:|---:|---:|---:|---:|---:|
| ZDT1 | 5.175e-3 | 5.633e-3 | 5.202e-3 | 4.961e-3 | 4.872e-3 | **4.47e-3** |
| ZDT2 | 5.405e-3 | 5.881e-3 | 5.539e-3 | 8.597e-2 | 1.665e-1 | **4.71e-3** |
| ZDT3 | 7.191e-3 | 5.568e-3 | 6.126e-3 | 5.349e-3 | 5.186e-3 | **4.998e-3** |
| ZDT4 | **9.953e-3** | 1.997e-2 | 2.32e0 | 8.542e0 | 6.938e0 | 3.979e-2 |
| ZDT6 | 1.637e-2 | 2.259e-2 | 4.828e-3 | 1.154e-2 | 2.588e-2 | **3.881e-3** |

**HV ↑**

| Problem | NSGA-II | D-NSGA-II | CGDE-NSGA-II | GDE3 | NSDE | OADE-NSGA-II |
|---|---:|---:|---:|---:|---:|---:|
| ZDT1 | 8.681e-1 | 8.671e-1 | 8.699e-1 | 8.686e-1 | 8.689e-1 | **8.708e-1** |
| ZDT2 | 5.341e-1 | 5.327e-1 | 5.365e-1 | 4.78e-1 | 4.218e-1 | **5.377e-1** |
| ZDT3 | 1.047e0 | 1.047e0 | 1.051e0 | 1.048e0 | 1.048e0 | **1.051e0** |
| ZDT4 | **8.594e-1** | 8.467e-1 | 1.647e-2 | 0 | 0 | 8.139e-1 |
| ZDT6 | 4.179e-1 | 4.089e-1 | 4.379e-1 | 4.249e-1 | 4.175e-1 | **4.381e-1** |

### DTLZ1–7 · 2 objectives

| Problem | GDE3 IGD ↓ | NSDE IGD ↓ | OADE IGD ↓ | GDE3 HV ↑ | NSDE HV ↑ | OADE HV ↑ |
|---|---:|---:|---:|---:|---:|---:|
| DTLZ1 | **0.002152** | 0.0021947 | 0.0022372 | 0.2334 | **0.23341** | 0.23324 |
| DTLZ2 | 0.0050022 | **0.0049256** | 0.0050875 | **0.41989** | 0.41984 | 0.41896 |
| DTLZ3 | 62.965 | 49.026 | **1.3754** | 0 | 0 | **0.07653** |
| DTLZ4 | 0.041919 | 0.04385 | **0.0051036** | 0.40442 | 0.40359 | **0.41887** |
| DTLZ5 | 0.0048942 | **0.0048705** | 0.0050283 | **0.41989** | 0.41984 | 0.41896 |
| DTLZ6 | 0.05143 | 0.036248 | **0.0049786** | 0.33729 | 0.36309 | **0.4199** |
| DTLZ7 | 0.0051824 | **0.0051745** | 0.074715 | 0.75054 | **0.75065** | 0.70712 |

### DTLZ1–7 · 3 objectives

| Problem | GDE3 IGD ↓ | NSDE IGD ↓ | OADE IGD ↓ | GDE3 HV ↑ | NSDE HV ↑ | OADE HV ↑ |
|---|---:|---:|---:|---:|---:|---:|
| DTLZ1 | 0.044413 | 0.042903 | **0.028733** | 0.17716 | 0.17747 | **0.18498** |
| DTLZ2 | 0.072544 | **0.072279** | 0.075634 | 0.67813 | 0.67966 | **0.68517** |
| DTLZ3 | 78.98 | 79.155 | **2.6145** | 0 | 0 | **0.052278** |
| DTLZ4 | **0.0716** | 0.072236 | 0.078493 | 0.68237 | **0.68423** | 0.68266 |
| DTLZ5 | 0.0057733 | **0.0055894** | 0.0058815 | 0.15072 | **0.15072** | 0.15042 |
| DTLZ6 | 0.19809 | 0.19075 | **0.0051463** | 0.03614 | 0.038802 | **0.1513** |
| DTLZ7 | 0.092683 | **0.078636** | 0.24952 | 1.1629 | **1.1743** | 1.1077 |

### DTLZ1–7 · 5 objectives

| Problem | GDE3 IGD ↓ | NSDE IGD ↓ | OADE IGD ↓ | GDE3 HV ↑ | NSDE HV ↑ | OADE HV ↑ |
|---|---:|---:|---:|---:|---:|---:|
| DTLZ1 | 40.043 | 42.883 | **1.4346** | 0 | 0 | **0.0050822** |
| DTLZ2 | 0.7371 | 0.74411 | **0.41012** | 0.044787 | 0.04559 | **0.49976** |
| DTLZ3 | 422.05 | 445.55 | **55.542** | **0** | **0** | **0** |
| DTLZ4 | 0.61536 | 0.64136 | **0.35983** | 0.13054 | 0.11588 | **0.68064** |
| DTLZ5 | 0.32043 | 0.33317 | **0.083825** | 0.0018291 | 0.0016681 | **0.013006** |
| DTLZ6 | 8.0726 | 8.2547 | **0.21884** | 0 | 0 | **0.011304** |
| DTLZ7 | 0.65408 | 0.67433 | **0.38548** | 0.27952 | 0.2597 | **1.2236** |

## Reports and reproducibility

- [ZDT per-problem results](docs/reports/zdt_six_fixed_oade_report.md)
- [DTLZ results by objective count](docs/reports/dtlz1_7_oade_gde3_nsde.md)
- [Pareto fronts](docs/reports/oade_zdt_pareto_fronts.md)
- [Effect of optimum location](docs/reports/bias_location_check_report.md)
- [Component ablations](docs/reports/mechanism_zdt46_report.md)
- [Parameter sensitivity](docs/reports/mechanism_sensitivity_report.md)
- [Implementation](docs/protocols/oade_implementations.md)
- [ZDT replication protocol](docs/protocols/zdt_six_fixed_oade.md)
- [Rust build and parity checks](CHANGELOG.md)
- [Documentation index](docs/index.md)

Reuse requires prior written permission and a citation identifying the version used. See [terms and suggested citation](LICENSE).
