# OADE-NSGA-II

**Language:** **English** | [Tiếng Việt](README.vi.md)

Reusing project material requires prior written permission and a citation identifying the version used. See the [permission terms and suggested citation](LICENSE).

OADE-NSGA-II combines DE/SBX offspring generation, F/CR adaptation, periodic opposition-based diversity injection, adaptive restart and NSGA-II survival. Version 0.2.0 integrates Rust acceleration into the fixed OADE solver. See the [release history, build instructions and parity results](CHANGELOG.md).

## Evidence summary (updated 27 November 2026)

- **Holds — ZDT6:** OADE is significantly better than all five baselines on IGD and four on HV. With the optimum moved inside the domain, OADE's IGD remains about 7 times better than NSGA-II's.
- **Only on the original ZDT — ZDT1/2/3:** OADE's significant advantage reverses when the optimum is not on the bound; NSGA-II then has 20–40% lower IGD than OADE.
- **Not won — ZDT4:** on the original problem OADE does not differ significantly from NSGA-II/D-NSGA-II. With the optimum away from the domain centre, OADE is trapped on a local front in 29/30 runs. The OBL benefit on ZDT4 comes mainly from the optimum lying at the centre.
- **Mechanisms:** there is no evidence yet that F/CR adaptation, operator-probability adaptation or restart improve quality. Fixed F/CR beats the full version on ZDT4; DE-only beats it on ZDT6.
- **Scope:** two-objective ZDT only, at one budget of 20,000 FE. The DTLZ1–7 comparison with GDE3 and NSDE is complete. WFG and real-world results are pending.

Details: [limitations when reading the comparison](#limitations-when-reading-the-comparison) and [research status](#research-status).

## Algorithm

| Component | Mechanism | Fixed values |
|---|---|---|
| Initialization | Seeded uniform, shared with every baseline | — |
| Offspring | One child per individual: DE with probability pDE, otherwise SBX + polynomial mutation | SBX η=20, p_c=0.9; mutation η=20 |
| DE | 70% DE/current-to-pbest/1 within the 5 nearest neighbours (normalized objective space), 30% DE/rand/1 over the population; binomial crossover; out-of-bound genes are clipped | 5 neighbours |
| F/CR adaptation | F ~ Cauchy(μF, 0.1), CR ~ N(μCR, 0.1); μ updated from nondominated DE trials (Lehmer mean for F), learning rate 0.1 | Initial μF=0.65, μCR=0.5 |
| pDE adaptation | DE versus SBX success rate, normalized by trial counts, clamped to [0.2, 0.8] | Initial pDE=0.5 |
| Periodic OBL | Every 10 generations, static (xl+xu−x) or dynamic (population-bound) reflection of part of the population | Jump rate 0.2 |
| Restart | When the ideal point has not moved for 20 generations and diversity has collapsed: keep 80% elites, regenerate the rest by OBL/Gaussian sampling | Tolerance 1e-4, diversity threshold 0.02 |
| Survival | NSGA-II nondominated sorting and crowding, with objective-space duplicate removal | — |

Every objective evaluation, including OBL and restart, counts toward the budget. [Production and research implementations](docs/protocols/oade_implementations.md) · [Source](src/oade_nsga2/).

## Current comparison baseline — six algorithms

As of 19 November 2026, the main comparison uses **OADE_NSGAII, NSGA2, DNSGA2, CGDE_NSGAII, GDE3 and NSDE**. CE-MOEA, R-NSGA-II and SDR-OLS are removed from the active suite. Their source/configurations remain for legacy reproducibility.

| Algorithm | Implementation | Comparison role |
|---|---|---|
| OADE-NSGA-II | Fixed local production solver | Proposed method |
| NSGA-II | pymoo | NSGA-II foundation |
| D-NSGA-II | pymoo | Diversity response; tested here on static problems |
| CGDE-NSGA-II | Existing local paper-based reconstruction | Cross-generation neighborhood DE |
| GDE3 | pymoo 0.6.2+ | DE parent–trial competition |
| NSDE | pymoo 0.6.2+ | DE variation with NSGA-II sorting/survival |

GDE3 and NSDE use the library search implementations: `DE/rand/1/bin`, F=0.5, CR=0.5, gamma=1e-4, bounce-back repair and default RankAndCrowding survival. All six receive the same uniform initialization per problem/seed. No new baseline search operator is reconstructed locally.

[Execution protocol](docs/protocols/zdt_six_fixed_oade.md) · [Suite configuration](config/suites/zdt_six_fixed_oade.yaml) · [Baseline registry](docs/protocols/baselines.md).

## Experiment settings and result status

| Item | Setting |
|---|---|
| Problems | ZDT1/2/3: D=30; ZDT4/6: D=10; M=2 throughout |
| Population / budget | 100 / at most 20,000 objective evaluations per run |
| Seeds | 42–71, 30 independent runs per algorithm/problem |
| Total | **900 fresh runs**, at most 18 million solver evaluations |
| Statistics | OADE versus five baselines: **50 endpoints**, global Holm, alpha=0.05 |
| Parallelism | Default 8 processes; `--jobs` overrides it |
| New output | `results/experiments/zdt_six_fixed_oade_v1/` |

<!-- six-solver-audited-results:start -->

**Completed: 900 runs, 899 valid.** Global Holm across 50 endpoints: **OADE better in 44, 6 nonsignificant, none significantly favoring a baseline**. CGDE–ZDT4 seed 63 collapsed; that group has 29 valid runs, all others 30. OADE has the best means on ZDT1/2/3/6; NSGA-II has the best means on ZDT4. [Audited report](docs/reports/zdt_six_fixed_oade_report.md).

Cells show mean (best run): min IGD/max HV; means and best runs are bolded separately using unrounded values. Metric best runs may use different seeds; NS does not establish equivalence.

### IGD ↓ — mean (best)

| Problem | NSGA2 | DNSGA2 | CGDE_NSGAII | GDE3 | NSDE | OADE_NSGAII |
|---|---:|---:|---:|---:|---:|---:|
| ZDT1 | 5.175e-3 (4.417e-3) | 5.633e-3 (4.97e-3) | 5.202e-3 (4.584e-3) | 4.961e-3 (4.469e-3) | 4.872e-3 (4.373e-3) | **4.47e-3** (**3.952e-3**) |
| ZDT2 | 5.405e-3 (4.938e-3) | 5.881e-3 (5.189e-3) | 5.539e-3 (4.774e-3) | 8.597e-2 (4.764e-3) | 1.665e-1 (4.535e-3) | **4.71e-3** (**4.149e-3**) |
| ZDT3 | 7.191e-3 (4.695e-3) | 5.568e-3 (5.049e-3) | 6.126e-3 (5.246e-3) | 5.349e-3 (4.917e-3) | 5.186e-3 (4.565e-3) | **4.998e-3** (**4.453e-3**) |
| ZDT4 | **9.953e-3** (4.767e-3) | 1.997e-2 (**4.574e-3**) | 2.32e0 (4.666e-1) | 8.542e0 (5.599e0) | 6.938e0 (3.668e0) | 3.979e-2 (4.636e-3) |
| ZDT6 | 1.637e-2 (1.299e-2) | 2.259e-2 (1.699e-2) | 4.828e-3 (4.24e-3) | 1.154e-2 (8.408e-3) | 2.588e-2 (7.242e-3) | **3.881e-3** (**3.461e-3**) |

### HV ↑ — mean (best)

| Problem | NSGA2 | DNSGA2 | CGDE_NSGAII | GDE3 | NSDE | OADE_NSGAII |
|---|---:|---:|---:|---:|---:|---:|
| ZDT1 | 8.681e-1 (8.686e-1) | 8.671e-1 (8.683e-1) | 8.699e-1 (8.706e-1) | 8.686e-1 (8.693e-1) | 8.689e-1 (8.695e-1) | **8.708e-1** (**8.713e-1**) |
| ZDT2 | 5.341e-1 (5.349e-1) | 5.327e-1 (5.345e-1) | 5.365e-1 (5.373e-1) | 4.78e-1 (5.356e-1) | 4.218e-1 (5.359e-1) | **5.377e-1** (**5.38e-1**) |
| ZDT3 | 1.047e0 (1.049e0) | 1.047e0 (1.048e0) | 1.051e0 (1.051e0) | 1.048e0 (1.049e0) | 1.048e0 (1.049e0) | **1.051e0** (**1.052e0**) |
| ZDT4 | **8.594e-1** (8.686e-1) | 8.467e-1 (8.688e-1) | 1.647e-2 (2.453e-1) | 0 (0) | 0 (0) | 8.139e-1 (**8.693e-1**) |
| ZDT6 | 4.179e-1 (4.226e-1) | 4.089e-1 (4.17e-1) | 4.379e-1 (4.385e-1) | 4.249e-1 (4.297e-1) | 4.175e-1 (4.315e-1) | **4.381e-1** (**4.385e-1**) |

<!-- deb-metrics-results:start -->

These additional tables use the same 899 valid runs: 29 for CGDE–ZDT4 and 30 for every other group. Mean and population variance (denominator R, `ddof=0`) summarize per-run metric values. Lower Υ and Δ are better; the lowest mean per problem is bolded using unrounded values. These are descriptive statistics; the Holm tests below apply only to IGD/HV. Tables II/III follow the numbering of Deb et al. (2002).

### Table II — Convergence metric Υ ↓

For each algorithm: **first row = Mean, second row = Variance**.

<table>
  <thead>
    <tr><th>Algorithm</th><th>ZDT1</th><th>ZDT2</th><th>ZDT3</th><th>ZDT4</th><th>ZDT6</th></tr>
  </thead>
  <tbody>
    <tr><td rowspan="2">NSGA2</td><td align="right">2.2348e-03</td><td align="right">2.4863e-03</td><td align="right">1.3769e-03</td><td align="right"><strong>6.9653e-03</strong></td><td align="right">1.6054e-02</td></tr>
    <tr><td align="right">7.0131e-08</td><td align="right">1.3827e-07</td><td align="right">1.2695e-08</td><td align="right">1.4216e-05</td><td align="right">4.4706e-06</td></tr>
    <tr><td rowspan="2">DNSGA2</td><td align="right">2.8974e-03</td><td align="right">3.2709e-03</td><td align="right">1.6760e-03</td><td align="right">1.3031e-02</td><td align="right">2.2695e-02</td></tr>
    <tr><td align="right">1.5361e-07</td><td align="right">3.3720e-07</td><td align="right">2.6135e-08</td><td align="right">4.6938e-04</td><td align="right">8.9087e-06</td></tr>
    <tr><td rowspan="2">CGDE_NSGAII</td><td align="right"><strong>7.2046e-04</strong></td><td align="right"><strong>7.2782e-04</strong></td><td align="right"><strong>8.4640e-04</strong></td><td align="right">2.5441e+00</td><td align="right"><strong>5.6601e-04</strong></td></tr>
    <tr><td align="right">2.4015e-09</td><td align="right">3.2820e-09</td><td align="right">2.6503e-09</td><td align="right">3.1629e+00</td><td align="right">1.7199e-09</td></tr>
    <tr><td rowspan="2">GDE3</td><td align="right">1.8007e-03</td><td align="right">1.8516e-03</td><td align="right">1.4047e-03</td><td align="right">2.6912e+01</td><td align="right">1.0764e-02</td></tr>
    <tr><td align="right">2.2505e-08</td><td align="right">2.0834e-07</td><td align="right">9.2944e-09</td><td align="right">5.1855e+01</td><td align="right">2.1147e-06</td></tr>
    <tr><td rowspan="2">NSDE</td><td align="right">1.6374e-03</td><td align="right">1.3625e-03</td><td align="right">1.2684e-03</td><td align="right">2.6735e+01</td><td align="right">7.4932e-03</td></tr>
    <tr><td align="right">1.2610e-08</td><td align="right">4.6051e-07</td><td align="right">4.8345e-09</td><td align="right">5.1947e+01</td><td align="right">2.0685e-06</td></tr>
    <tr><td rowspan="2">OADE_NSGAII</td><td align="right">7.8155e-04</td><td align="right">7.4881e-04</td><td align="right">8.5883e-04</td><td align="right">3.8085e-02</td><td align="right">1.2273e-03</td></tr>
    <tr><td align="right">3.3734e-09</td><td align="right">3.7071e-09</td><td align="right">2.2691e-09</td><td align="right">5.9209e-03</td><td align="right">1.8040e-08</td></tr>
  </tbody>
</table>

### Table III — Diversity metric Δ ↓

For each algorithm: **first row = Mean, second row = Variance**.

<table>
  <thead>
    <tr><th>Algorithm</th><th>ZDT1</th><th>ZDT2</th><th>ZDT3</th><th>ZDT4</th><th>ZDT6</th></tr>
  </thead>
  <tbody>
    <tr><td rowspan="2">NSGA2</td><td align="right">3.4968e-01</td><td align="right">3.4559e-01</td><td align="right">5.5206e-01</td><td align="right">4.0147e-01</td><td align="right">3.3786e-01</td></tr>
    <tr><td align="right">8.1914e-04</td><td align="right">9.5195e-04</td><td align="right">6.1092e-04</td><td align="right">2.5620e-02</td><td align="right">6.0995e-04</td></tr>
    <tr><td rowspan="2">DNSGA2</td><td align="right"><strong>3.3776e-01</strong></td><td align="right"><strong>3.4071e-01</strong></td><td align="right">5.4211e-01</td><td align="right"><strong>3.9833e-01</strong></td><td align="right">3.5114e-01</td></tr>
    <tr><td align="right">5.6915e-04</td><td align="right">1.0573e-03</td><td align="right">3.4178e-04</td><td align="right">6.5907e-03</td><td align="right">7.1913e-04</td></tr>
    <tr><td rowspan="2">CGDE_NSGAII</td><td align="right">5.1806e-01</td><td align="right">5.5545e-01</td><td align="right">6.6530e-01</td><td align="right">8.1657e-01</td><td align="right">6.6988e-01</td></tr>
    <tr><td align="right">4.5954e-03</td><td align="right">3.5296e-03</td><td align="right">1.1084e-03</td><td align="right">3.2703e-03</td><td align="right">1.6770e-03</td></tr>
    <tr><td rowspan="2">GDE3</td><td align="right">3.5093e-01</td><td align="right">4.4231e-01</td><td align="right">5.3140e-01</td><td align="right">9.4363e-01</td><td align="right"><strong>3.3060e-01</strong></td></tr>
    <tr><td align="right">6.8594e-04</td><td align="right">4.8431e-02</td><td align="right">3.4406e-04</td><td align="right">5.9575e-03</td><td align="right">5.9186e-04</td></tr>
    <tr><td rowspan="2">NSDE</td><td align="right">3.4990e-01</td><td align="right">5.2035e-01</td><td align="right"><strong>5.2847e-01</strong></td><td align="right">9.2765e-01</td><td align="right">3.5644e-01</td></tr>
    <tr><td align="right">9.1802e-04</td><td align="right">8.3941e-02</td><td align="right">3.7982e-04</td><td align="right">1.2274e-02</td><td align="right">1.5135e-02</td></tr>
    <tr><td rowspan="2">OADE_NSGAII</td><td align="right">3.6366e-01</td><td align="right">3.6948e-01</td><td align="right">5.4395e-01</td><td align="right">4.0232e-01</td><td align="right">3.4681e-01</td></tr>
    <tr><td align="right">1.0134e-03</td><td align="right">8.4133e-04</td><td align="right">5.1888e-04</td><td align="right">2.5441e-02</td><td align="right">7.6387e-04</td></tr>
  </tbody>
</table>

Υ uses 500 approximately equal arc-length reference points on analytical ZDT fronts. Δ uses the true extremes and consecutive nondominated-point distances; on ZDT3, inter-segment gaps remain part of the original formula. [Method and limitations](docs/protocols/deb_metrics.md).

[CSV Υ](results/experiments/zdt_six_fixed_oade_v1/derived/deb_metrics/convergence_metric_results.csv) · [CSV Δ](results/experiments/zdt_six_fixed_oade_v1/derived/deb_metrics/diversity_metric_results.csv) · [Excel](results/experiments/zdt_six_fixed_oade_v1/derived/deb_metrics/experimental_results.xlsx) · [Per-run data](results/experiments/zdt_six_fixed_oade_v1/derived/deb_metrics/detailed_run_results.csv)

<!-- deb-metrics-results:end -->

Holm outcomes in **IGD / HV** order; +: OADE significantly better, NS: no detected difference.

| Baseline | ZDT1 | ZDT2 | ZDT3 | ZDT4 | ZDT6 | OADE better / 10 |
|---|---|---|---|---|---|---:|
| NSGA2 | + / + | + / + | + / + | NS / NS | + / + | 8 |
| DNSGA2 | + / + | + / + | + / + | NS / NS | + / + | 8 |
| CGDE_NSGAII | + / + | + / + | + / + | + / + | + / NS | 9 |
| GDE3 | + / + | + / + | + / + | + / + | + / + | 10 |
| NSDE | + / + | + / + | NS / + | + / + | + / + | 9 |

![Paired effects after global Holm](docs/reports/figures/zdt_six/paired_effects.png)

Color shows rank-biserial effects (positive favors OADE), not percentage improvement. GDE3/NSDE had lower measured runtime but poor ZDT4 quality (HV=0); NSDE–ZDT3 IGD and CGDE–ZDT6 HV remain nonsignificant. Independent recalculation matched 900 primary records, 30 summaries and 50 tests, with zero objective/IGD/HV discrepancy. [Statistical data and interpretation limits](docs/reports/zdt_six_fixed_oade_report.md).

![IGD median and IQR, current six-solver study](docs/reports/figures/zdt_six/igd_log_comparison.png)

Points show medians and segments show Q1–Q3 on a shared log10 axis, not confidence intervals. [All-seed IGD](docs/reports/figures/zdt_six/igd_distribution.png) · [HV](docs/reports/figures/zdt_six/hv_distribution.png) · [Runtime](docs/reports/figures/zdt_six/runtime_distribution.png) · [OADE Pareto fronts from current data](docs/reports/oade_zdt_pareto_fronts.md).

<!-- six-solver-audited-results:end -->

## Comparison on DTLZ1–7

OADE-NSGA-II, GDE3 and NSDE ran on 21 configurations (seven problems with two, three or five objectives), with population 100, a budget of 20,000 evaluations, five workers and 20 paired seeds (42–61). Of 1,260 runs, 1,259 were valid. NSDE returned a collapsed front on DTLZ4 with M = 2 at seed 52. Its statistics for that configuration use 19 runs.

Each cell gives the mean (best run) across valid seeds. Bold marks the best mean and best individual run separately within each row, using unrounded values.

Each statistical table counts outcomes across seven problems at the indicated M. Paired Wilcoxon tests use Holm correction across all 42 comparisons per metric at α = 0.05.

### M = 2

#### IGD ↓ — mean (best)

| Problem | GDE3 | NSDE | OADE_NSGAII |
|---|---:|---:|---:|
| DTLZ1 | **0.002152** (**0.002041**) | 0.002195 (0.002061) | 0.002237 (0.002125) |
| DTLZ2 | 0.005002 (0.004687) | **0.004926** (**0.004604**) | 0.005088 (0.004664) |
| DTLZ3 | 62.96 (45.36) | 49.03 (31.52) | **1.375** (**0.00981**) |
| DTLZ4 | 0.04192 (0.004745) | 0.04385 (**0.004689**) | **0.005104** (0.004788) |
| DTLZ5 | 0.004894 (0.004672) | **0.004871** (**0.00459**) | 0.005028 (0.004656) |
| DTLZ6 | 0.05143 (0.0428) | 0.03625 (0.02978) | **0.004979** (**0.004626**) |
| DTLZ7 | 0.005182 (0.004857) | **0.005174** (**0.00484**) | 0.07471 (0.004851) |

#### HV ↑ — mean (best)

| Problem | GDE3 | NSDE | OADE_NSGAII |
|---|---:|---:|---:|
| DTLZ1 | 0.2334 (0.2335) | **0.2334** (**0.2335**) | 0.2332 (0.2334) |
| DTLZ2 | **0.4199** (**0.4202**) | 0.4198 (0.4201) | 0.419 (0.4194) |
| DTLZ3 | 0 (0) | 0 (0) | **0.07653** (**0.4115**) |
| DTLZ4 | 0.4044 (0.4201) | 0.4036 (**0.4202**) | **0.4189** (0.4193) |
| DTLZ5 | **0.4199** (**0.4202**) | 0.4198 (0.4201) | 0.419 (0.4194) |
| DTLZ6 | 0.3373 (0.3537) | 0.3631 (0.3744) | **0.4199** (**0.4202**) |
| DTLZ7 | 0.7505 (0.7509) | **0.7507** (0.7511) | 0.7071 (**0.7518**) |

#### Paired comparisons by seed

| Metric | Comparator | OADE better | No significant difference | Comparator better |
|---|---|---:|---:|---:|
| IGD | GDE3 | 2 | 4 | 1 |
| IGD | NSDE | 2 | 5 | 0 |
| HV | GDE3 | 1 | 2 | 4 |
| HV | NSDE | 1 | 2 | 4 |

### M = 3

#### IGD ↓ — mean (best)

| Problem | GDE3 | NSDE | OADE_NSGAII |
|---|---:|---:|---:|
| DTLZ1 | 0.04441 (**0.02615**) | 0.0429 (0.02731) | **0.02873** (0.02649) |
| DTLZ2 | 0.07254 (**0.06803**) | **0.07228** (0.06848) | 0.07563 (0.06981) |
| DTLZ3 | 78.98 (48.69) | 79.16 (59.08) | **2.615** (**0.1064**) |
| DTLZ4 | **0.0716** (0.06821) | 0.07224 (**0.06785**) | 0.07849 (0.07285) |
| DTLZ5 | 0.005773 (0.005313) | **0.005589** (**0.005194**) | 0.005881 (0.005321) |
| DTLZ6 | 0.1981 (0.148) | 0.1908 (0.1469) | **0.005146** (**0.004874**) |
| DTLZ7 | 0.09268 (0.0725) | **0.07864** (0.07205) | 0.2495 (**0.07192**) |

#### HV ↑ — mean (best)

| Problem | GDE3 | NSDE | OADE_NSGAII |
|---|---:|---:|---:|
| DTLZ1 | 0.1772 (**0.1863**) | 0.1775 (0.1856) | **0.185** (0.1862) |
| DTLZ2 | 0.6781 (0.6868) | 0.6797 (0.6884) | **0.6852** (**0.6961**) |
| DTLZ3 | 0 (0) | 0 (0) | **0.05228** (**0.5899**) |
| DTLZ4 | 0.6824 (**0.6966**) | **0.6842** (0.6964) | 0.6827 (0.6946) |
| DTLZ5 | 0.1507 (**0.1513**) | **0.1507** (0.1509) | 0.1504 (0.1508) |
| DTLZ6 | 0.03614 (0.05541) | 0.0388 (0.05349) | **0.1513** (**0.1515**) |
| DTLZ7 | 1.163 (1.19) | **1.174** (1.201) | 1.108 (**1.229**) |

#### Paired comparisons by seed

| Metric | Comparator | OADE better | No significant difference | Comparator better |
|---|---|---:|---:|---:|
| IGD | GDE3 | 2 | 2 | 3 |
| IGD | NSDE | 2 | 2 | 3 |
| HV | GDE3 | 1 | 5 | 1 |
| HV | NSDE | 1 | 5 | 1 |

### M = 5

#### IGD ↓ — mean (best)

| Problem | GDE3 | NSDE | OADE_NSGAII |
|---|---:|---:|---:|
| DTLZ1 | 40.04 (13.45) | 42.88 (20.66) | **1.435** (**0.1231**) |
| DTLZ2 | 0.7371 (0.6662) | 0.7441 (0.6495) | **0.4101** (**0.3677**) |
| DTLZ3 | 422 (199.2) | 445.5 (290.8) | **55.54** (**17.12**) |
| DTLZ4 | 0.6154 (0.4654) | 0.6414 (0.5029) | **0.3598** (**0.3195**) |
| DTLZ5 | 0.3204 (0.2048) | 0.3332 (0.2456) | **0.08382** (**0.04724**) |
| DTLZ6 | 8.073 (7.073) | 8.255 (7.646) | **0.2188** (**0.1378**) |
| DTLZ7 | 0.6541 (0.5933) | 0.6743 (0.5905) | **0.3855** (**0.3665**) |

#### HV ↑ — mean (best)

| Problem | GDE3 | NSDE | OADE_NSGAII |
|---|---:|---:|---:|
| DTLZ1 | 0 (0) | 0 (0) | **0.005082** (**0.07045**) |
| DTLZ2 | 0.04479 (0.09509) | 0.04559 (0.1074) | **0.4998** (**0.6204**) |
| DTLZ3 | **0** (**0**) | **0** (**0**) | **0** (**0**) |
| DTLZ4 | 0.1305 (0.3268) | 0.1159 (0.2856) | **0.6806** (**0.8197**) |
| DTLZ5 | 0.001829 (0.00621) | 0.001668 (0.007099) | **0.01301** (**0.01408**) |
| DTLZ6 | 0 (0) | 0 (0) | **0.0113** (**0.01207**) |
| DTLZ7 | 0.2795 (0.4666) | 0.2597 (0.4156) | **1.224** (**1.288**) |

#### Paired comparisons by seed

| Metric | Comparator | OADE better | No significant difference | Comparator better |
|---|---|---:|---:|---:|
| IGD | GDE3 | 7 | 0 | 0 |
| IGD | NSDE | 7 | 0 | 0 |
| HV | GDE3 | 5 | 2 | 0 |
| HV | NSDE | 5 | 2 | 0 |

[DTLZ1–7 report and data](docs/reports/dtlz1_7_oade_gde3_nsde.md).

## Limitations when reading the comparison

### The advantage depends on where the optimum lies

On the original ZDT problems the optimum lies on the bound (ZDT1/2/3/6) or at the domain centre (ZDT4). A separate study of 3,720 new runs moved the optimum inside the domain with three shift vectors while keeping the Pareto front unchanged. The table shows the confirmation round (seeds 9100–9129):

| Problem | IGD(NSGA-II)/IGD(OADE), original | After shifting (3 vectors) |
|---|---:|---:|
| ZDT1 | 1.17 (+) | 0.63–0.66 (−) |
| ZDT2 | 1.12 (+) | 0.79–0.80 (−) |
| ZDT3 | 1.06 (+) | 0.59–0.61 (−) |
| ZDT4 | 2.13 (NS) | 0.035–0.048 (−) |
| ZDT6 | 4.01 (+) | 6.98–7.30 (+) |

Ratios are per-seed medians; above 1 favours OADE. `+`/`−` follow paired Wilcoxon tests with global Holm over 160 endpoints, IGD and HV in the same direction. Only NSGA-II was rerun; the other baselines were not.

- The OBL benefit on ZDT4 drops from 80.7-fold to nonsignificant when the optimum is off-centre; on the other problems OBL makes no difference.
- Clipping out-of-bound DE genes gives only about a 20% advantage on original ZDT6; it does not explain the ZDT1/2/3 advantage.
- For ZDT1/2/3/6 the shift |x − o| adds a kink at the optimum; ZDT4 uses a pure translation.

The 44/50-endpoint conclusion above therefore applies to the original ZDT problems only. [Report](docs/reports/bias_location_check_report.md) · [Protocol](docs/protocols/bias_location_check.md).

### Υ and Δ do not follow IGD/HV

OADE has the lowest mean Υ on no problem: CGDE leads on ZDT1/2/3/6 and NSGA-II on ZDT4, with OADE second on ZDT1/2/3/6. OADE also leads on no problem for Δ and is worse than NSGA-II on ZDT1/2 (0.364 versus 0.350; 0.369 versus 0.346). Δ therefore does not show OADE spreading solutions more evenly. Υ/Δ are descriptive only and have not been tested.

### Robustness on ZDT4

OADE's median ZDT4 IGD (6.26e-3) is better than NSGA-II's (8.09e-3), but the distribution has a heavy tail: 9/30 OADE runs have IGD > 1e-2, the worst 0.325. NSGA-II has 8/30 such runs, the worst only 0.023. This tail makes OADE's mean IGD about four times NSGA-II's.

No results from the old seven-algorithm study are relabeled, pooled or copied into the new comparison. The [previous ZDT v2 report](docs/reports/zdt_seven_fixed_oade_v2_report.md), original datasets remain **historical evidence**, including their original 60-endpoint correction and implementation limitations. Existing OADE-only mechanism/parameter studies below remain separate evidence.

## Run the new comparison

```powershell
# Inspect only; no solver execution.
.\.venv\Scripts\python.exe -m research benchmark-zdt-six --stage plan --jobs 8

$env:OMP_NUM_THREADS = "1"
$env:OPENBLAS_NUM_THREADS = "1"
$env:MKL_NUM_THREADS = "1"

# Fresh replication: use a NEW output directory.
.\.venv\Scripts\python.exe -m research benchmark-zdt-six --stage run --jobs 8 --out-dir results/experiments/zdt_six_replication

# Resume the same study with unchanged source/configuration/environment.
.\.venv\Scripts\python.exe -m research benchmark-zdt-six --stage run --jobs 8 --resume
```

Use `--stage report --resume` to regenerate completed-study tables. Use a new `--out-dir` for replication; do not run the legacy `benchmark-zdt-seven` command for this suite. Objective calls inside all solvers count toward the cap; preserve actual FE when interpreting convergence. Recorded runtime includes implementation, worker and machine effects; see the report for its limits.

## Parameter effects on ZDT4 and ZDT6

The OFAT study completed **2,100/2,100 valid runs**: 35 configurations × 2 problems × 30 fresh seeds (7000–7029), population 100 and a 20,000-FE cap per run. After Holm across **124 endpoints**, the reference was better in **15**, tested levels in **5**, and **104 were nonsignificant**. An endpoint is a problem × level-versus-reference × metric; shared references do not make these independent experiments. [Audited report](docs/reports/mechanism_sensitivity_report.md) · [Complete tables](docs/reports/mechanism_sensitivity_tables.md) · [Protocol and levels](docs/protocols/mechanism_sensitivity.md).

**References:** static parameters use full production OADE; mean F/CR/pDE use matched **held-value** references at 0.65/0.5/0.5. Only the parameter being studied is held; the other adaptive parameters remain active. Held-level results are not direct tests against full adaptive OADE. Lower IGD and higher HV are better.

### Which parameters affect quality?

“Better/worse” below describes the tested level relative to its reference at Holm p < 0.05. **NS** means no difference was detected, not equivalence. Every endpoint uses 30 paired seeds.

| Parameter and reference | ZDT4: IGD | ZDT4: HV | ZDT6: IGD | ZDT6: HV |
|---|---|---|---|---|
| OBL interval, ref. 10 | 5/20/40 NS | 5/20/40 NS | 5/20/40 NS | 5/20/40 NS |
| OBL jump rate, ref. 0.2 | **0.05 worse**; 0.1/0.4 NS | **0.05 worse**; 0.1/0.4 NS | All tested levels NS | All tested levels NS |
| Patience, tolerance, diversity threshold, elite ratio | All tested levels NS | All tested levels NS | All tested levels NS | All tested levels NS |
| DE neighbors, ref. 5 | 3/10/20 NS | 3/10/20 NS | 3/10/20 NS | 3/10/20 NS |
| Held mean F, ref. 0.65 | **0.5 better; 0.8/0.9 worse**; 0.4 NS | **0.4/0.5 better; 0.8/0.9 worse** | **0.5 worse**; 0.4/0.8/0.9 NS | **0.4/0.5 worse**; 0.8/0.9 NS |
| Held mean CR, ref. 0.5 | All tested levels NS | All tested levels NS | **0.9 worse**; 0.1/0.3/0.7 NS | **0.3 better; 0.7/0.9 worse**; 0.1 NS |
| Held pDE, ref. 0.5 | **0.2 worse**; 0.35/0.65/0.8 NS | **0.2 worse**; 0.35/0.65/0.8 NS | All tested levels NS | **0.8 better; 0.2 worse**; 0.35/0.65 NS |

![Paired HV changes across parameter levels on ZDT4 and ZDT6](docs/reports/figures/mechanism_sensitivity/paired_hv_overview.png)

Positive favors the tested level; negative favors the reference. Teal is ZDT4, brown ZDT6. Filled points follow Holm; open points are NS. Intervals are **unadjusted** 95% paired-bootstrap CIs. Values are paired median HV differences divided by the reference median, not median per-seed percentage improvements. Panels use separate ranges. The [IGD overview](docs/reports/figures/mechanism_sensitivity/paired_igd_overview.png) uses a signed pseudo-log axis to retain long intervals; see the [12-figure reading guide](docs/reports/mechanism_sensitivity_figures.md).

### Quality achieved in representative comparisons

Values are **group median (best run): reference → tested level**, not medians of paired differences. Parentheses contain the best of the 30 runs for that metric. Statistical conclusions come from the paired tests, not from differences between medians or best runs.

| Problem | Single-parameter change | Median IGD ↓ | Median HV ↑ | Holm conclusion |
|---|---|---:|---:|---|
| ZDT4 | OBL jump rate 0.2 → 0.05 | 0.00541441 → 0.0721610 | 0.867651 → 0.762704 | Both worse; p=0.005069 / 0.006915 |
| ZDT4 | Held mean F 0.65 → 0.5 | 0.00480515 → 0.00451561 | 0.869223 → 0.870173 | Both better; p=0.005565 / 9.691×10⁻⁶ |
| ZDT6 | Held mean F 0.65 → 0.5 | 0.00382934 → 0.00402787 | 0.438053 → 0.437742 | Both worse; p=0.006208 / 0.005069 |
| ZDT6 | Held mean CR 0.5 → 0.3 | 0.00373864 → 0.00366901 | 0.438227 → 0.438471 | IGD NS; HV better, p=0.048311 |
| ZDT6 | Held pDE 0.5 → 0.8 | 0.00381187 → 0.00366338 | 0.438208 → 0.438799 | IGD NS; HV better, p=3.037×10⁻⁵ |

![Quality distributions at held mean F levels](docs/reports/figures/mechanism_sensitivity/levels_mean_F.png)

Lower held F helps ZDT4 in specific comparisons, while F=0.5 hurts ZDT6. Each point is one seed; boxes are Q1–Q3 and diamonds are medians. IGD uses log10 coordinates, HV linear axes. The dotted vertical line is the held reference. All tails remain visible; heights across panels with different ranges are not directly comparable.

![Quality distributions at OBL jump-rate levels](docs/reports/figures/mechanism_sensitivity/levels_obl_jump_rate.png)

Jump rate 0.05 hurts ZDT4; the remaining contrasts do not establish 0.2 as optimal. Box/point definitions match the F figure; the reference here is full production with jump rate 0.2.

**Empirical conclusion:** no alternative level was shown to improve both problems and both metrics consistently. CR=0.3 and pDE=0.8 have evidence of HV-only improvement on ZDT6; the CR result is close to the significance threshold. Restart settings can change behavior without a detected quality gain: on ZDT6, patience=5 produced 102 completed restarts in 19/30 seeds, versus 8 in 6/30 seeds for full, yet both quality endpoints remained NS. On ZDT4, full and the tested restart-parameter variants had no completed restarts.

This two-problem OFAT study does not test interactions or optimize parameter combinations. Do not combine favorable levels into a new configuration without validation, extrapolate to DTLZ/WFG, or change production defaults from these tables. Competitors were not rerun, so the study does not revise the six-algorithm comparison above. [Data and 124-endpoint audit](results/experiments/mechanism_sensitivity_v1/derived/audit.json).

## Other component studies and documentation

Component-study code and protocols remain available. Earlier component results were removed. A subsequent 480-run ZDT4/ZDT6 mechanism study has an [audited report and R figures](docs/reports/mechanism_zdt46_report.md), with explicit provenance limitations: full OADE wins 6 endpoints, interventions win 4, and 18 are nonsignificant after Holm across 28 endpoints. Each intervention changes one component of the full version:

| Intervention | ZDT4 (IGD/HV) | ZDT6 (IGD/HV) |
|---|---|---|
| OBL off | Full better | NS |
| SBX only | Full better | Full better |
| Fixed mean F/CR | **Variant better** | NS |
| DE only | NS | **Variant better** |
| Fixed pDE, global neighbourhood, restart off | NS | NS |

DE is necessary, but the adaptive mechanisms have not shown a benefit. Restart never completed on ZDT4 (0/30 seeds) and only 6 times in 5/30 seeds on ZDT6, so its effect could not be assessed. The ZDT4 OBL benefit comes mainly from the optimum at the domain centre (see [limitations](#the-advantage-depends-on-where-the-optimum-lies)).

- [Fixed and research OADE implementations](docs/protocols/oade_implementations.md)
- [Restart ablation](docs/protocols/restart_comparison.md)
- [Periodic diversity injection](docs/protocols/diversity_injection.md)
- [Probability adaptation](docs/protocols/probability_ablation.md)
- [Baseline corrections and reconstruction assumptions](docs/protocols/baseline_paper_corrections.md)
- [Experiment registry](docs/protocols/experiment_registry.md)
- [Documentation index](docs/index.md)

## Research status

| Item | Status |
|---|---|
| Algorithm implementation, pipeline, data audits | Complete |
| Six-algorithm ZDT comparison (900 runs) | Complete, audited |
| Mechanism ablation (480 runs) and parameter OFAT (2,100 runs) | Complete, ZDT4/ZDT6 only |
| Optimum-location bias check (3,720 runs) | Complete; no separate-path audit yet |
| DTLZ1–7 with all five baselines | DTLZ1 with M = 2, 3 completed for 30 seeds before the six-solver run stopped. [DTLZ protocol](docs/protocols/dtlz_six_fixed_oade.md) |
| DTLZ1–7 with GDE3 and NSDE | Completed 1,260 runs (1,259 valid), M = 2, 3, 5, 20 seeds, 20,000 FE. [Combined results](docs/reports/dtlz1_7_oade_gde3_nsde.md) |
| WFG and shifted problems with all baselines | Not run with the current algorithm set |
| Tuned baselines (GDE3/NSDE use fixed F=0.5, CR=0.5), MOEA/D-DE | Not available |
| Manuscript and literature review | Not written; [manuscript](docs/manuscript/manuscript.md) is currently an evidence summary |
