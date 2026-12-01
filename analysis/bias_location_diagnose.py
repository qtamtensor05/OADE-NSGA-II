"""Diagnostic round: which OADE component loses to NSGA-II when the optimum moves inside the box?

Context: bias_location_confirm_v1 showed that on shifted ZDT1/2/3 NSGA-II beats OADE
(median IGD(NSGA2)/IGD(OADE) = 0.59-0.80) although clip repair and OBL were ruled out.
This round (FRESH seeds 9200-9229) ablates the remaining candidates one at a time.
Written BEFORE running; nothing from earlier rounds is reused.

Arms (all OADE arms subclass the production solver; the default configuration is
verified to reproduce production results exactly before any run)
-----------------------------------------------------------------------------------
OADE      production solver, unchanged
DEonly    operator probability fixed at pDE=1 (no SBX)               -> tests "SBX path is the culprit / helps"
SBXonly   operator probability fixed at pDE=0 (no DE)                -> tests "DE path is the culprit / helps"
DEglobal  every DE trial is DE/rand/1 (no objective-space neighbourhood / current-to-pbest)
DElocal   every DE trial is current-to-pbest/1 in the 5-neighbour set
FixedFCR  mean F=0.65 and mean CR=0.5 held (no F/CR learning)
CR09      mean CR held at 0.9 (F still learned)                      -> CR=0.5 may be too low for separable problems
PM1D      SBX-path mutation probability 1/D instead of 1/(D ln N)    -> OADE's mutation is ~4.6x weaker than NSGA-II's at D=30
NSGA2     pymoo defaults (reference)
NSDE      pymoo NSDE, DE/rand/1/bin, F=CR=0.5, bounce-back (is DE per se inferior to NSGA-II here?)

Problems: ZDT1/2/3 (primary), ZDT6 (secondary: OADE wins there) x {original, shift_a, shift_b}.

Pre-specified predictions (decided before the run)
--------------------------------------------------
H-SBX  : if the DE path is the culprit, SBXonly beats OADE on shifted ZDT1/2/3 and DEonly loses to OADE;
         if the SBX path is the culprit, the reverse holds.
H-NB   : if the objective-space neighbourhood is the culprit, DEglobal beats OADE and DElocal loses to it.
H-CR   : if CR=0.5 limits progress on shifted problems, CR09 beats OADE.
H-AD   : if F/CR learning hurts, FixedFCR beats OADE.
H-PM   : if weak mutation hurts, PM1D beats OADE.
An arm "explains" the deficit if, on shifted ZDT1/2/3, it has significantly lower IGD than OADE
in >= 4 of the 6 problem x shift cells (Holm, family A) and is not significantly worse on the original problems.

Tests
-----
Family A (ZDT1/2/3): 9 contrasts (every arm vs OADE) x 3 problems x 3 variants = 81 paired Wilcoxon tests on IGD, one Holm family.
Family B (ZDT6)    : 9 x 1 x 3 = 27 paired Wilcoxon tests on IGD, one Holm family.
Family C (all)     : original-vs-shifted interaction (Mann-Whitney on per-seed log IGD(OADE)/IGD(arm)):
                     8 OADE-family arms plus NSGA2 and NSDE = 9 contrasts x 4 problems x 2 shifts = 72 tests, one Holm family.
HV, convergence checkpoints (IGD at ~5k/10k/15k FE) and component telemetry are descriptive.

Usage: python analysis/bias_location_diagnose.py --stage smoke|run|report [--jobs N]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import sys
import time
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE))
OUT = ROOT / "results/experiments/bias_location_diagnose_v1"

import numpy as np  # noqa: E402

import bias_location_confirm as bc  # noqa: E402  (problem definitions and reference fronts)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

POP, BUDGET = 100, 20_000
SEEDS = list(range(9200, 9230))
PROBLEMS = [("zdt1", 30), ("zdt2", 30), ("zdt3", 30), ("zdt6", 10)]
VARIANTS = ["original", "shift_a", "shift_b"]
SHIFTED = ["shift_a", "shift_b"]
OADE_ARMS = {
    "OADE": {},
    "DEonly": {"pde": 1.0},
    "SBXonly": {"pde": 0.0},
    "DEglobal": {"p_global": 1.0},
    "DElocal": {"p_global": 0.0},
    "FixedFCR": {"hold_F": 0.65, "hold_CR": 0.5},
    "CR09": {"hold_CR": 0.9},
    "PM1D": {"pm_one_over_d": True},
}
ALGOS = [*OADE_ARMS, "NSGA2", "NSDE"]
CONTRASTS = [a for a in ALGOS if a != "OADE"]
CHECKPOINTS = (5000, 10000, 15000)
REF = bc.REF


def make_diag_class():
    """OADE with switches; with an empty configuration it consumes RNG exactly like production."""
    from scipy.stats import cauchy

    from oade_nsga2 import OADE_NSGAII
    from oade_nsga2 import algorithm as alg_mod
    from oade_nsga2.core import CreationMode, Individual
    from oade_nsga2 import operators as ops

    class DiagOADE(OADE_NSGAII):
        def __init__(self, problem, pop_size=100, n_gen=100, *, seed=42, cfg=None):
            super().__init__(problem, pop_size, n_gen, seed=seed)
            self.cfg = dict(cfg or {})
            self.n_fill = 0
            if self.cfg.get("pm_one_over_d"):
                self.pm = 1.0 / self.n_var

        def _de(self, idx, neighbor_indices):
            p_global = self.cfg.get("p_global", 0.3)
            target = self.population[idx]
            F = float(np.clip(cauchy.rvs(loc=self.mean_F, scale=0.1), 0.1, 1.0))
            CR = float(np.clip(np.random.normal(self.mean_CR, 0.1), 0.0, 1.0))
            use_global = np.random.rand() < p_global
            if use_global:
                r1, r2, r3 = random.sample(self.population, 3)
                mutant = r1.X + F * (r2.X - r3.X)
            else:
                mutant = ops._neighborhood_mutant(target, neighbor_indices[idx], self.population, F)
            trial = ops._binomial_crossover(target.X, mutant, CR, self.n_var)
            child = Individual()
            child.X = np.clip(trial, self.xl, self.xu)
            child.creation_mode = CreationMode.DE
            child.used_F = F
            child.used_CR = CR
            return child

        def _create_one_child(self, idx, neighbor_indices):
            if self.cfg.get("pde") is not None:
                self.prob_de = self.cfg["pde"]
            if self.cfg.get("hold_F") is not None:
                self.mean_F = self.cfg["hold_F"]
            if self.cfg.get("hold_CR") is not None:
                self.mean_CR = self.cfg["hold_CR"]
            if np.random.rand() < self.prob_de:
                return self._de(idx, neighbor_indices)
            return alg_mod.sbx_crossover_mutation(
                alg_mod.tournament_selection(self.population),
                alg_mod.tournament_selection(self.population),
                self.xl, self.xu, self.n_var, self.pc, self.pm, self.eta_c, self.eta_m)

        def _fill_if_too_small(self, population):
            self.n_fill += max(0, self.pop_size - len(population))
            return super()._fill_if_too_small(population)

    return DiagOADE


class Tracker:
    """IGD of the current nondominated set at the first generation boundary past each checkpoint."""

    def __init__(self, budgeted, igd):
        self.b, self.igd, self.rec = budgeted, igd, {}

    def __call__(self, x, f):
        from shared.fronts import non_dominated_xy
        for thr in CHECKPOINTS:
            if thr not in self.rec and self.b.n_eval >= thr:
                _, nd = non_dominated_xy(np.asarray(x, float), np.asarray(f, float))
                self.rec[thr] = float(self.igd(nd))


def run_oade(arm, problem, seed, budget, tracker=None):
    from oade_nsga2 import OADE_NSGAII, ProblemWrapper
    from shared.evaluation import BudgetedProblem, EvaluationBudgetExceeded
    budgeted = BudgetedProblem(problem, budget)
    cls = OADE_NSGAII if arm == "OADE" else make_diag_class()
    kwargs = {} if arm == "OADE" else {"cfg": OADE_ARMS[arm]}
    solver = cls(ProblemWrapper(budgeted), pop_size=POP, n_gen=budget, seed=seed, **kwargs)
    if tracker is not None:
        tracker.b = budgeted
    cb = (lambda g, t: tracker(np.asarray([i.X for i in solver.population]),
                               np.asarray([i.F for i in solver.population]))) if tracker else None
    try:
        solver.run(progress_callback=cb)
    except EvaluationBudgetExceeded:
        pass
    x = np.asarray([i.X for i in solver.population], float)
    f = np.asarray([i.F for i in solver.population], float)
    tele = dict(final_prob_de=float(solver.prob_de), final_mean_F=float(solver.mean_F),
                final_mean_CR=float(solver.mean_CR), n_fill=int(getattr(solver, "n_fill", 0)))
    return x, f, budgeted.n_eval, tele


def run_pymoo(algo, problem, seed, budget, tracker=None):
    from pymoo.algorithms.moo.nsde import NSDE
    from pymoo.algorithms.moo.nsga2 import NSGA2
    from pymoo.core.callback import Callback
    from pymoo.optimize import minimize
    from shared.evaluation import BudgetedProblem, EvaluationBudgetExceeded
    from shared.population import make_initial_population
    from shared.pymoo_execution import FixedInitialSampling

    budgeted = BudgetedProblem(problem, budget)
    sampling = FixedInitialSampling(make_initial_population(problem, POP, seed), seed)
    if algo == "NSGA2":
        alg = NSGA2(pop_size=POP, sampling=sampling)
    else:
        alg = NSDE(pop_size=POP, sampling=sampling, variant="DE/rand/1/bin", F=0.5, CR=0.5,
                   gamma=1e-4, de_repair="bounce-back")

    class CB(Callback):
        def notify(self, algorithm):
            if tracker is not None and algorithm.pop is not None:
                tracker.b = budgeted
                tracker(algorithm.pop.get("X"), algorithm.pop.get("F"))

    res = None
    try:
        res = minimize(budgeted, alg, termination=("n_eval", budget), seed=seed, verbose=False,
                       copy_algorithm=False, callback=CB())
    except EvaluationBudgetExceeded:
        pass
    if res is not None and res.X is not None:
        x, f = np.atleast_2d(res.X), np.atleast_2d(res.F)
    else:
        x, f = alg.pop.get("X"), alg.pop.get("F")
    return x, f, budgeted.n_eval, {}


def run_one(task):
    algo, name, n_var, variant, seed = task
    from pymoo.indicators.hv import HV
    from pymoo.indicators.igd import IGD
    from shared.evaluation import BudgetedProblem, validate_result
    from shared.fronts import non_dominated_xy

    problem = bc.make_problem(name, n_var, variant)
    ref = np.asarray(REF[name])
    igd = IGD(ref)
    tracker = Tracker(None, igd)
    t0 = time.perf_counter()
    if algo in OADE_ARMS:
        x, f, n_eval, tele = run_oade(algo, problem, seed, BUDGET, tracker)
    else:
        x, f, n_eval, tele = run_pymoo(algo, problem, seed, BUDGET, tracker)
    runtime = time.perf_counter() - t0
    x, f = non_dominated_xy(x, f)
    f_check = np.atleast_2d(bc.make_problem(name, n_var, variant).evaluate(x))
    v = validate_result(x, f, problem)
    row = dict(algo=algo, problem=name, variant=variant, seed=seed, n_eval=n_eval, runtime=runtime,
               valid=bool(v.valid), status=v.status, max_f_err=float(np.max(np.abs(f_check - f))), **tele)
    for thr in CHECKPOINTS:
        row[f"igd_{thr // 1000}k"] = tracker.rec.get(thr)
    if v.valid:
        row["IGD"] = float(igd(f))
        row["HV"] = float(HV(ref_point=ref.max(axis=0) + 0.1)(f))
    return row


def sanity():
    bc.sanity()
    from shared.fronts import non_dominated_xy
    for name, n_var, variant in (("zdt1", 30, "shift_a"), ("zdt6", 10, "original")):
        problem = bc.make_problem(name, n_var, variant)
        a = run_oade("OADE", problem, 7, 3000)
        b = run_oade("DEonly", problem, 7, 3000)  # differs on purpose
        c_cls = make_diag_class()
        from oade_nsga2 import ProblemWrapper
        from shared.evaluation import BudgetedProblem, EvaluationBudgetExceeded
        bp = BudgetedProblem(problem, 3000)
        s = c_cls(ProblemWrapper(bp), pop_size=POP, n_gen=3000, seed=7, cfg={})
        try:
            s.run()
        except EvaluationBudgetExceeded:
            pass
        fc = np.asarray([i.F for i in s.population])
        assert a[2] == bp.n_eval and np.array_equal(a[1], fc), "default DiagOADE must equal production"
        assert not np.array_equal(a[1], b[1]), "DEonly must differ from production"
    print("sanity: default DiagOADE reproduces production exactly; arms differ as intended")


def tasks(seeds):
    return [(a, n, d, v, s) for (n, d) in PROBLEMS for v in VARIANTS for a in ALGOS for s in seeds]


def execute(task_list, jobs, out_file):
    from concurrent.futures import ProcessPoolExecutor, as_completed
    done = set()
    if out_file.exists():
        for line in out_file.read_text().splitlines():
            r = json.loads(line)
            done.add((r["algo"], r["problem"], r["variant"], r["seed"]))
    todo = [t for t in task_list if (t[0], t[1], t[3], t[4]) not in done]
    print(f"{len(task_list)} tasks, {len(todo)} to run, jobs={jobs}", flush=True)
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=jobs) as ex, out_file.open("a") as fh:
        futs = [ex.submit(run_one, t) for t in todo]
        for i, fut in enumerate(as_completed(futs), 1):
            fh.write(json.dumps(fut.result()) + "\n")
            fh.flush()
            if i % 100 == 0 or i == len(todo):
                print(f"  {i}/{len(todo)}  {time.time()-t0:.0f}s", flush=True)


def holm(tests, alpha=0.05):
    order = sorted(range(len(tests)), key=lambda i: tests[i]["p"])
    m, running = len(tests), 0.0
    for k, i in enumerate(order):
        running = max(running, min(1.0, (m - k) * tests[i]["p"]))
        tests[i]["p_holm"] = running
        tests[i]["sig"] = running < alpha


def report(out_file):
    from scipy.stats import mannwhitneyu, wilcoxon
    rows = [json.loads(l) for l in out_file.read_text().splitlines()]
    data = {}
    for r in rows:
        data.setdefault((r["algo"], r["problem"], r["variant"]), {})[r["seed"]] = r

    def vals(a, p, v, m):
        d = data[(a, p, v)]
        return {s: d[s][m] for s in d if d[s]["valid"] and d[s].get(m) is not None}

    med = lambda a, p, v, m: float(np.median(list(vals(a, p, v, m).values())))
    L = ["# Diagnostic round: results\n",
         f"Runs: {len(rows)}; invalid: {sum(not r['valid'] for r in rows)}; max |F re-eval error|: "
         f"{max(r['max_f_err'] for r in rows):.1e}; max n_eval: {max(r['n_eval'] for r in rows)}; "
         f"seeds {SEEDS[0]}-{SEEDS[-1]}\n"]

    L.append("## Median IGD\n")
    L.append("| Problem | Variant | " + " | ".join(ALGOS) + " |")
    L.append("|---|---|" + "---:|" * len(ALGOS))
    for p, _ in PROBLEMS:
        for v in VARIANTS:
            L.append(f"| {p} | {v} | " + " | ".join(f"{med(a, p, v, 'IGD'):.3e}" for a in ALGOS) + " |")

    L.append("\n## Median IGD relative to NSGA2 (<1: better than NSGA2)\n")
    L.append("| Problem | Variant | " + " | ".join(a for a in ALGOS if a != "NSGA2") + " |")
    L.append("|---|---|" + "---:|" * (len(ALGOS) - 1))
    for p, _ in PROBLEMS:
        for v in VARIANTS:
            ref = med("NSGA2", p, v, "IGD")
            L.append(f"| {p} | {v} | " + " | ".join(
                f"{med(a, p, v, 'IGD') / ref:.2f}" for a in ALGOS if a != "NSGA2") + " |")

    # paired tests
    paired = []
    for alt in CONTRASTS:
        for p, _ in PROBLEMS:
            for v in VARIANTS:
                A, B = vals("OADE", p, v, "IGD"), vals(alt, p, v, "IGD")
                ss = sorted(set(A) & set(B))
                d = np.array([B[s] - A[s] for s in ss])        # negative: arm has lower IGD (better)
                pv = 1.0 if np.all(d == 0) else wilcoxon(d, zero_method="wilcox").pvalue
                paired.append(dict(alt=alt, problem=p, variant=v, n=len(ss), median_diff=float(np.median(d)),
                                   arm_wins=int((d < 0).sum()), ratio=float(np.exp(np.median(
                                       [math.log(B[s] / A[s]) for s in ss]))), p=float(pv),
                                   family="A" if p != "zdt6" else "B"))
    for fam in ("A", "B"):
        holm([t for t in paired if t["family"] == fam])

    def sym(t):
        if not t["sig"]:
            return "≈"
        return "+" if t["median_diff"] < 0 else "−"

    L.append("\n## Each arm versus production OADE (IGD)\n")
    L.append("Cell: median per-seed IGD(arm)/IGD(OADE) (<1: arm better), Holm symbol (+ arm significantly better, "
             "− significantly worse, ≈ NS), seeds where the arm is better. Family A = ZDT1/2/3 (81 tests), "
             "family B = ZDT6 (27 tests).\n")
    for p, _ in PROBLEMS:
        L.append(f"### {p}\n")
        L.append("| Arm | " + " | ".join(VARIANTS) + " |")
        L.append("|---|" + "---|" * len(VARIANTS))
        for alt in CONTRASTS:
            cells = []
            for v in VARIANTS:
                t = next(t for t in paired if (t["alt"], t["problem"], t["variant"]) == (alt, p, v))
                cells.append(f"{t['ratio']:.2f} ({sym(t)}, {t['arm_wins']}/30)")
            L.append(f"| {alt} | " + " | ".join(cells) + " |")
        L.append("")

    L.append("## Decision rule: arms that beat OADE on shifted ZDT1/2/3 (cells of 6) and are not worse on originals\n")
    L.append("| Arm | significantly better in shifted cells | significantly worse in shifted cells | "
             "significantly worse on original (of 3) |")
    L.append("|---|---:|---:|---:|")
    verdicts = {}
    for alt in CONTRASTS:
        sh = [t for t in paired if t["alt"] == alt and t["family"] == "A" and t["variant"] in SHIFTED]
        og = [t for t in paired if t["alt"] == alt and t["family"] == "A" and t["variant"] == "original"]
        better = sum(t["sig"] and t["median_diff"] < 0 for t in sh)
        worse = sum(t["sig"] and t["median_diff"] > 0 for t in sh)
        worse_o = sum(t["sig"] and t["median_diff"] > 0 for t in og)
        verdicts[alt] = dict(better=better, worse=worse, worse_original=worse_o,
                             explains=bool(better >= 4 and worse_o == 0))
        L.append(f"| {alt} | {better}/6 | {worse}/6 | {worse_o}/3 |{' **explains**' if verdicts[alt]['explains'] else ''}")

    # interaction family C
    inter = []
    for alt in CONTRASTS:
        for p, _ in PROBLEMS:
            r = {}
            for v in VARIANTS:
                A, B = vals("OADE", p, v, "IGD"), vals(alt, p, v, "IGD")
                r[v] = np.array([math.log(A[s] / B[s]) for s in sorted(set(A) & set(B))])
            for v in SHIFTED:
                pv = mannwhitneyu(r["original"], r[v], alternative="two-sided").pvalue
                inter.append(dict(alt=alt, problem=p, shift=v, ratio_orig=float(np.exp(np.median(r["original"]))),
                                  ratio_shift=float(np.exp(np.median(r[v]))), p=float(pv)))
    holm(inter)
    L.append("\n## Interaction (original vs shifted): median IGD(OADE)/IGD(arm), Holm over 72\n")
    L.append("Above 1 the arm is better than OADE. `*` marks a significant change between original and shifted.\n")
    L.append("| Arm | Problem | original | shift_a | shift_b |")
    L.append("|---|---|---:|---:|---:|")
    for alt in CONTRASTS:
        for p, _ in PROBLEMS:
            ts = {t["shift"]: t for t in inter if t["alt"] == alt and t["problem"] == p}
            L.append(f"| {alt} | {p} | {ts['shift_a']['ratio_orig']:.2f} | "
                     f"{ts['shift_a']['ratio_shift']:.2f}{' *' if ts['shift_a']['sig'] else ''} | "
                     f"{ts['shift_b']['ratio_shift']:.2f}{' *' if ts['shift_b']['sig'] else ''} |")

    L.append("\n## Convergence: median IGD at FE checkpoints (shifted problems)\n")
    for p, _ in PROBLEMS:
        for v in SHIFTED:
            L.append(f"### {p} {v}\n")
            L.append("| Arm | ~5k FE | ~10k FE | ~15k FE | final |")
            L.append("|---|---:|---:|---:|---:|")
            for a in ALGOS:
                L.append(f"| {a} | " + " | ".join(
                    f"{med(a, p, v, m):.3e}" for m in ("igd_5k", "igd_10k", "igd_15k", "IGD")) + " |")
            L.append("")

    L.append("## OADE telemetry (medians over seeds)\n")
    L.append("| Problem | Variant | final pDE | final mean F | final mean CR | random fills |")
    L.append("|---|---|---:|---:|---:|---:|")
    for p, _ in PROBLEMS:
        for v in VARIANTS:
            L.append(f"| {p} | {v} | " + " | ".join(
                f"{med('OADE', p, v, m):.3g}" for m in ("final_prob_de", "final_mean_F", "final_mean_CR", "n_fill")) + " |")

    L.append("\n## Median HV (descriptive)\n")
    L.append("| Problem | Variant | " + " | ".join(ALGOS) + " |")
    L.append("|---|---|" + "---:|" * len(ALGOS))
    for p, _ in PROBLEMS:
        for v in VARIANTS:
            L.append(f"| {p} | {v} | " + " | ".join(f"{med(a, p, v, 'HV'):.4f}" for a in ALGOS) + " |")

    text = "\n".join(L) + "\n"
    (OUT / "report.md").write_text(text, encoding="utf-8")
    json.dump(dict(paired=paired, interaction=inter, verdicts=verdicts), (OUT / "tests.json").open("w"), indent=1)
    print(text)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["smoke", "run", "report"], required=True)
    ap.add_argument("--jobs", type=int, default=10)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if a.stage == "smoke":
        sanity()
        f = ROOT / "tmp/smoke/bias_location_diagnose.jsonl"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.unlink(missing_ok=True)
        execute([t for t in tasks(SEEDS[:1]) if t[1] in ("zdt1", "zdt6") and t[3] != "shift_b"], a.jobs, f)
        for l in f.read_text().splitlines():
            r = json.loads(l)
            print(f"{r['algo']:9s} {r['problem']} {r['variant']:8s} n_eval={r['n_eval']} {r['status']} "
                  f"IGD={r.get('IGD', float('nan')):.3e} 5k={r['igd_5k']} fill={r.get('n_fill')} {r['runtime']:.1f}s")
    elif a.stage == "run":
        execute(tasks(SEEDS), a.jobs, OUT / "runs.jsonl")
        report(OUT / "runs.jsonl")
    else:
        report(OUT / "runs.jsonl")
