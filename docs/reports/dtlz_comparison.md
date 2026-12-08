# DTLZ results

[README](../../README.md) · [ZDT](zdt_comparison.md) · [Tiếng Việt](dtlz_comparison.vi.md)

GapSearch leads mean HV on six of seven problems at M = 2 and all seven at M = 3 and 5. DTLZ4 illustrates the trade-off. NSDE leads mean HV at M = 2, while at M = 3 GapSearch leads HV and NSDE leads IGD. The five-objective ranking below applies in the original objective coordinates.

## Evaluation settings

30 paired seeds (301–330), uniform initialization shared by all algorithms within each seed, population N = 100 and a cap of 20,000 objective evaluations including OBL and restarts. Tables show arithmetic means. Bold marks the best unrounded mean. For M = 2, 3, 5 objectives, D = M + k − 1, with k = 5 for DTLZ1, 10 for DTLZ2–6 and 20 for DTLZ7. The HV reference is the componentwise maximum of the reference front plus 0.1. GapSearch uses adjacent pairs for M = 2 and three nearest neighbors for M = 3 and 5. The five-objective policy uses 3% radius slack and 512 Sobol directions when its respective selection conditions apply.

| Algorithm | Settings used |
|---|---|
| [OADE](../../config/algorithms/oade_nsga2.yaml) | Initial DE probability 0.5, five neighbors, initial mean F/CR = 0.65/0.5. SBX probability 0.9, ηc = ηm = 20, per-variable mutation probability 1/(D ln N). OBL every 10 generations (including index 0), jump rate 0.2. Adaptive restart after 20 stagnant generations, tolerance 1e-4, diversity threshold 0.02, elite fraction 0.8. |
| [OADE-GapSearch](../../config/algorithms/oade_gapsearch.yaml) | Same OADE settings. Allocate 16 offspring to coordinate polling, 24 to coordinate transfer and up to 18 to midpoint interpolation. DE/SBX fills the remaining slots. |
| [GDE3](../../config/algorithms/gde3.yaml), [NSDE](../../config/algorithms/nsde.yaml) | DE/rand/1/bin, F = 0.5, CR = 0.5, γ = 1e-4, bounce-back. |

[OADE and OADE-GapSearch mechanisms](../protocols/oade_implementations.md) · [Baseline implementations and papers](../protocols/baselines.md)

## DTLZ1–7 · 2 objectives

All 840 runs passed validation. Each problem used 30 paired seeds (301–330), the same uniform starting population of 100 for all four algorithms, and a cap of 20,000 evaluations. Tables show arithmetic means. Against pre-integration OADE, paired Wilcoxon tests favored GapSearch on 5/7 problems for IGD and 7/7 for HV after Holm correction across all 42 comparisons (α = 0.05). [Per-seed results](../../src/research/gap_dtlz2obj.csv) · [Paired tests](../../src/research/gap_dtlz2obj_paired.csv)

**IGD ↓**

| Problem | GDE3 | NSDE | Original OADE | OADE-GapSearch |
|---|---:|---:|---:|---:|
| DTLZ1 | 2.18e-3 | 2.19e-3 | 2.43e-3 | **2.08e-3** |
| DTLZ2 | 5.05e-3 | 5.01e-3 | 5.07e-3 | **4.88e-3** |
| DTLZ3 | 5.92e1 | 4.80e1 | 1.83e0 | **4.91e-3** |
| DTLZ4 | 5.01e-3 | 5.12e-3 | 5.06e-3 | **4.86e-3** |
| DTLZ5 | 4.93e-3 | 4.91e-3 | 5.00e-3 | **4.74e-3** |
| DTLZ6 | 5.18e-2 | 3.58e-2 | 4.96e-3 | **4.82e-3** |
| DTLZ7 | 5.12e-3 | 5.17e-3 | 8.24e-2 | **4.92e-3** |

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

## DTLZ1–7 · 3 objectives

Means over 30 paired seeds (301–330), population 100 and a 20,000-evaluation cap. The official runner reproduced the archived IGD, HV and evaluation counts exactly on all 210 GapSearch runs. On DTLZ4, GDE3 and NSDE achieved lower IGD than GapSearch. [CSV](../../src/research/gap_dtlz_many.csv) · [Paired tests](../../src/research/gap_dtlz_many_paired.csv)

**IGD ↓**

| Problem | GDE3 | NSDE | Original OADE | OADE-GapSearch |
|---|---:|---:|---:|---:|
| DTLZ1 | 3.90e-2 | 3.82e-2 | 6.26e-2 | **2.94e-2** |
| DTLZ2 | 7.24e-2 | **7.22e-2** | 7.77e-2 | 7.23e-2 |
| DTLZ3 | 8.41e1 | 7.97e1 | 3.09e0 | **7.50e-2** |
| DTLZ4 | 7.18e-2 | **7.05e-2** | 7.75e-2 | 7.72e-2 |
| DTLZ5 | 5.56e-3 | 5.57e-3 | 5.98e-3 | **5.28e-3** |
| DTLZ6 | 1.92e-1 | 1.95e-1 | **5.16e-3** | 5.23e-3 |
| DTLZ7 | 7.95e-2 | 7.90e-2 | 3.49e-1 | **7.65e-2** |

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

## DTLZ1–7 · 5 objectives

Means over 30 paired seeds (301–330), population 100 and a cap of 20,000 evaluations. All 210 official OADE-GapSearch runs matched the research results exactly for IGD, HV, evaluation count and validation status. [CSV](../../src/research/gap_coverage_confirm.csv) · [Replay](../../src/research/verify_gap_five.py)

**IGD ↓**

| Problem | GDE3 | NSDE | Original OADE | OADE-GapSearch |
|---|---:|---:|---:|---:|
| DTLZ1 | 4.06e1 | 3.47e1 | 3.04e0 | **8.62e-2** |
| DTLZ2 | 7.55e-1 | 7.42e-1 | 4.17e-1 | **2.49e-1** |
| DTLZ3 | 4.36e2 | 4.43e2 | 6.49e1 | **2.66e-1** |
| DTLZ4 | 6.28e-1 | 6.42e-1 | 3.67e-1 | **2.45e-1** |
| DTLZ5 | 3.36e-1 | 3.08e-1 | 8.57e-2 | **6.72e-3** |
| DTLZ6 | 8.21e0 | 8.18e0 | 1.99e-1 | **6.22e-3** |
| DTLZ7 | 6.59e-1 | 6.66e-1 | 3.88e-1 | **2.94e-1** |

**HV ↑**

| Problem | GDE3 | NSDE | Original OADE | OADE-GapSearch |
|---|---:|---:|---:|---:|
| DTLZ1 | 0 | 0 | 0.002720051 | **0.07502357** |
| DTLZ2 | 0.04182129 | 0.04857443 | 0.4708724 | **1.115098** |
| DTLZ3 | 0 | 0 | 0 | **1.047323** |
| DTLZ4 | 0.1267444 | 0.1226923 | 0.6666692 | **1.146361** |
| DTLZ5 | 0.002091131 | 0.001799371 | 0.01243589 | **0.01530718** |
| DTLZ6 | 0 | 0 | 0.01167174 | **0.01533835** |
| DTLZ7 | 0.271233 | 0.2592645 | 1.207963 | **1.833394** |

### Sensitivity to objective shifts and scaling

All 2,100 runs on five-objective DTLZ1–7 passed validation (30 paired seeds, 20,000-evaluation cap). IGD and HV were scored in the original coordinates. Of 14 problem–metric pairs, OADE-GapSearch degraded significantly in 12 under translation, 8 under objective-specific scaling, and 12 under both transformations; the corresponding counts for original OADE were 2, 0, and 1 (paired Wilcoxon, Holm-adjusted). Multiplying all objectives by 10 produced no significant degradation for either algorithm. On DTLZ6, combined scaling and translation raised mean GapSearch IGD from 6.22e-3 to 3.88e-1, compared with 2.14e-1 for original OADE under the same transformation. [Transformations and paired results](../../src/research/affine_five_report.md)
