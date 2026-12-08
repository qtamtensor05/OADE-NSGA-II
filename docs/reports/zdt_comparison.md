# ZDT results

[README](../../README.md) · [DTLZ](dtlz_comparison.md) · [Tiếng Việt](zdt_comparison.vi.md)

OADE-GapSearch leads both controls on mean IGD and HV across all five problems. On ZDT4 its mean IGD is 4.16e-3 versus 1.42e-2 for original OADE and 2.40e-2 for NSGA-II. On ZDT6 it also improves on original OADE (3.44e-3 versus 3.92e-3).

## Evaluation settings

30 paired seeds (301–330), uniform initialization shared by all algorithms within each seed, population N = 100 and a cap of 20,000 objective evaluations including OBL and restarts. Tables show arithmetic means. Bold marks the best unrounded mean. Two objectives. D = 30 for ZDT1–3 and 10 for ZDT4/6. IGD uses 1,000 reference points (200 per segment on ZDT3). HV reference point (1.1, 1.1).

| Algorithm | Settings used |
|---|---|
| [OADE](../../config/algorithms/oade_nsga2.yaml) | Initial DE probability 0.5, five neighbors, initial mean F/CR = 0.65/0.5. SBX probability 0.9, ηc = ηm = 20, per-variable mutation probability 1/(D ln N). OBL every 10 generations (including index 0), jump rate 0.2. Adaptive restart after 20 stagnant generations, tolerance 1e-4, diversity threshold 0.02, elite fraction 0.8. |
| [OADE-GapSearch](../../config/algorithms/oade_gapsearch.yaml) | Same OADE settings. Allocate 16 offspring to coordinate polling, 24 to coordinate transfer and up to 18 to midpoint interpolation. DE/SBX fills the remaining slots. |
| [NSGA-II](../../config/algorithms/nsga2.yaml) | pymoo 0.6.2 · SBX p = 0.9, ηc = 15, p(variable) = 0.5 · PM p = 0.9, ηm = 20, p(variable) = 1/D. |

[OADE and OADE-GapSearch mechanisms](../protocols/oade_implementations.md) · [Baseline implementations and papers](../protocols/baselines.md)

## Mean IGD and HV

Means over 30 paired seeds (301–330), population 100, with a cap of 20,000 evaluations per run. The official solver exactly reproduced the archived IGD, HV and evaluation counts in all 150 GapSearch runs. [ZDT1–3](../../src/research/gap_zdt123.csv) · [ZDT4, ZDT6](../../src/research/coordinate_confirm.csv)

**IGD ↓**

| Problem | NSGA-II | Original OADE | OADE-GapSearch |
|---|---:|---:|---:|
| ZDT1 | 5.17e-3 | 4.54e-3 | **4.23e-3** |
| ZDT2 | 5.31e-3 | 4.81e-3 | **4.66e-3** |
| ZDT3 | 5.55e-3 | 5.38e-3 | **5.00e-3** |
| ZDT4 | 2.40e-2 | 1.42e-2 | **4.16e-3** |
| ZDT6 | 1.57e-2 | 3.92e-3 | **3.44e-3** |

**HV ↑**

| Problem | NSGA-II | Original OADE | OADE-GapSearch |
|---|---:|---:|---:|
| ZDT1 | 0.8681924 | 0.8708826 | **0.8712954** |
| ZDT2 | 0.5342883 | 0.5376612 | **0.5380459** |
| ZDT3 | 1.3256677 | 1.3288226 | **1.3290390** |
| ZDT4 | 0.8404367 | 0.8529244 | **0.8712879** |
| ZDT6 | 0.4832952 | 0.5026359 | **0.5040961** |
