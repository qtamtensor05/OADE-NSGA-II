# OADE-NSGA-II

**English** | [Tiếng Việt](README.vi.md)

OADE-NSGA-II is a multi-objective optimizer that combines differential evolution and simulated binary crossover with NSGA-II survival. A Python implementation and optional Rust acceleration are available.

The original **OADE-NSGA-II** is preserved in [oade_nsga2](src/oade_nsga2/) and runs with [its baseline configuration](config/algorithms/oade_nsga2.yaml). **OADE-GapSearch** is a separate algorithm derived from OADE, with [its own package](src/oade_nsga2_gapsearch/) and [benchmark configuration](config/algorithms/oade_gapsearch.yaml). It adds GapSearch for two and three objectives and uses the original operators for four or more. The five-objective extension remains in [research](src/research/gap_dtlz_many_report.md).

## Benchmark results

All runs used a budget of 20,000 objective evaluations. Lower inverted generational distance (IGD) and higher hypervolume (HV) indicate better results.

| Benchmark | Result |
|---|---|
| ZDT · 2 objectives | OADE-GapSearch had the lowest mean IGD and highest mean HV on all five tested problems against NSGA-II and pre-integration OADE. |
| DTLZ1–7 · 2 objectives | OADE-GapSearch had the lowest mean IGD on all seven problems and the highest mean HV on six. NSDE had the highest mean HV on DTLZ4. |
| DTLZ1–7 · 3 objectives | GapSearch led in mean HV on all seven problems. Against standard OADE, paired tests favored GapSearch on six problems for HV and four for IGD. |
| DTLZ1–7 · 5 objectives | OADE achieved significantly lower IGD than both baselines on all seven problems and higher HV on five. The other two HV comparisons per baseline were inconclusive. |

The five-objective DTLZ table comes from the earlier study (1,259/1,260 valid runs across all objective counts). The shifted-ZDT experiment also used pre-integration OADE. Moving the optimum into the interior reversed the IGD ranking against NSGA-II on ZDT1–3.

### ZDT

Means over 30 paired seeds (301–330), population 100, with a cap of 20,000 evaluations per run. The official solver exactly reproduced the archived IGD, HV and evaluation counts in all 150 GapSearch runs. [ZDT1–3](src/research/gap_zdt123.csv) · [ZDT4, ZDT6](src/research/coordinate_confirm.csv)

**IGD ↓**

| Problem | NSGA-II | Original OADE | OADE-GapSearch |
|---|---:|---:|---:|
| ZDT1 | 0.0051747 | 0.0045372 | **0.0042292** |
| ZDT2 | 0.0053092 | 0.0048136 | **0.0046573** |
| ZDT3 | 0.0055486 | 0.0053806 | **0.0050030** |
| ZDT4 | 0.0240074 | 0.0142259 | **0.0041649** |
| ZDT6 | 0.0157107 | 0.0039244 | **0.0034392** |

**HV ↑**

| Problem | NSGA-II | Original OADE | OADE-GapSearch |
|---|---:|---:|---:|
| ZDT1 | 0.8681924 | 0.8708826 | **0.8712954** |
| ZDT2 | 0.5342883 | 0.5376612 | **0.5380459** |
| ZDT3 | 1.3256677 | 1.3288226 | **1.3290390** |
| ZDT4 | 0.8404367 | 0.8529244 | **0.8712879** |
| ZDT6 | 0.4832952 | 0.5026359 | **0.5040961** |

### DTLZ1–7 · 2 objectives

All 840 runs passed validation. Each problem used 30 paired seeds (301–330), the same uniform starting population of 100 for all four algorithms, and a cap of 20,000 evaluations. Tables show arithmetic means. Against pre-integration OADE, paired Wilcoxon tests favored GapSearch on 5/7 problems for IGD and 7/7 for HV after Holm correction across all 42 comparisons (α = 0.05). [Per-seed results](src/research/gap_dtlz2obj.csv) · [Paired tests](src/research/gap_dtlz2obj_paired.csv)

**IGD ↓**

| Problem | GDE3 | NSDE | Original OADE | OADE-GapSearch |
|---|---:|---:|---:|---:|
| DTLZ1 | 0.0021846 | 0.0021921 | 0.0024257 | **0.0020787** |
| DTLZ2 | 0.0050530 | 0.0050148 | 0.0050700 | **0.0048776** |
| DTLZ3 | 59.2384144 | 47.9526669 | 1.8349765 | **0.0049087** |
| DTLZ4 | 0.0050111 | 0.0051230 | 0.0050590 | **0.0048561** |
| DTLZ5 | 0.0049285 | 0.0049096 | 0.0050006 | **0.0047362** |
| DTLZ6 | 0.0517835 | 0.0358290 | 0.0049584 | **0.0048239** |
| DTLZ7 | 0.0051241 | 0.0051729 | 0.0823890 | **0.0049186** |

**HV ↑**

| Problem | GDE3 | NSDE | Original OADE | OADE-GapSearch |
|---|---:|---:|---:|---:|
| DTLZ1 | 0.2333820 | 0.2334194 | 0.2330777 | **0.2335064** |
| DTLZ2 | 0.4198928 | 0.4198872 | 0.4190050 | **0.4201702** |
| DTLZ3 | 0.0000000 | 0.0000000 | 0.0769111 | **0.4200596** |
| DTLZ4 | 0.4198915 | **0.4199143** | 0.4189139 | 0.4198286 |
| DTLZ5 | 0.4198928 | 0.4198872 | 0.4190050 | **0.4201702** |
| DTLZ6 | 0.3364805 | 0.3638969 | 0.4199225 | **0.4202042** |
| DTLZ7 | 0.7505940 | 0.7506933 | 0.7022365 | **0.7517686** |

### DTLZ1–7 · 3 objectives

Means over 30 paired seeds (301–330), population 100 and a 20,000-evaluation cap. The official runner reproduced the archived IGD, HV and evaluation counts exactly on all 210 GapSearch runs. On DTLZ4, GDE3 and NSDE achieved lower IGD than GapSearch. [CSV](src/research/gap_dtlz_many.csv) · [Paired tests](src/research/gap_dtlz_many_paired.csv)

**IGD ↓**

| Problem | GDE3 | NSDE | Original OADE | OADE-GapSearch |
|---|---:|---:|---:|---:|
| DTLZ1 | 0.03902195 | 0.03824942 | 0.06255783 | **0.02943667** |
| DTLZ2 | 0.0723686 | **0.07218568** | 0.07767727 | 0.07228897 |
| DTLZ3 | 84.09072 | 79.66281 | 3.093507 | **0.07495982** |
| DTLZ4 | 0.07175493 | **0.07052502** | 0.07752036 | 0.07724503 |
| DTLZ5 | 0.005563239 | 0.005573003 | 0.005978753 | **0.005276948** |
| DTLZ6 | 0.1920003 | 0.1950447 | **0.00516493** | 0.005234206 |
| DTLZ7 | 0.07950742 | 0.07897491 | 0.3490411 | **0.07654018** |

**HV ↑**

| Problem | GDE3 | NSDE | Original OADE | OADE-GapSearch |
|---|---:|---:|---:|---:|
| DTLZ1 | 0.1793113 | 0.1799855 | 0.171101 | **0.1845373** |
| DTLZ2 | 0.6792385 | 0.6790349 | 0.6853653 | **0.7106074** |
| DTLZ3 | 0 | 0 | 0.01326361 | **0.6988181** |
| DTLZ4 | 0.6850484 | 0.6875027 | 0.68506 | **0.6983421** |
| DTLZ5 | 0.1507655 | 0.1506888 | 0.1504896 | **0.1513506** |
| DTLZ6 | 0.03833869 | 0.03733332 | 0.1513274 | **0.1514486** |
| DTLZ7 | 1.169028 | 1.170579 | 1.050449 | **1.213182** |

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
