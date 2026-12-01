"""Compare the fixed OADE solver, Rust sorting, and Rust sorting + adaptation."""
import ctypes
import hashlib
import json
from contextlib import ExitStack
from pathlib import Path
from time import perf_counter
from unittest.mock import patch

import numpy as np
from pymoo.problems import get_problem
from pymoo.indicators.igd import IGD
from pymoo.indicators.hv import HV

from benchmark import native_sorter, reference
from baseline import control
from oade_control import selection, operators
from oade_control.algorithm import OADE_NSGAII
from oade_control.core import CreationMode, ProblemWrapper


class NativeAdaptation(OADE_NSGAII):
    def _update_adaptive_parameters(self, offspring, *, reference_population=None):
        de = [i for i in offspring if i.creation_mode == CreationMode.DE]
        sbx = [i for i in offspring if i.creation_mode == CreationMode.SBX]
        if not de and not sbx:
            return
        pool = self.population + offspring if reference_population is None else reference_population
        values = np.ascontiguousarray([i.F for i in pool], dtype=np.float64)
        trials = np.ascontiguousarray([i.F for i in de + sbx], dtype=np.float64)
        assert values.shape[1] == trials.shape[1]
        flags = np.empty(len(trials), dtype=np.uint8)
        self.kernel(values.ctypes.data, len(values), trials.ctypes.data,
                    len(trials), trials.shape[1], flags.ctypes.data)
        accepted = [i for i, flag in zip(de, flags) if flag]
        if de and sbx:
            rate_de = len(accepted) / len(de)
            rate_sbx = int(flags[len(de):].sum()) / len(sbx)
            if rate_de + rate_sbx > 0:
                target = rate_de / (rate_de + rate_sbx)
                self.prob_de = float(np.clip(0.9 * self.prob_de + 0.1 * target, 0.2, 0.8))
        if accepted:
            f = np.array([i.used_F for i in accepted])
            cr = np.array([i.used_CR for i in accepted])
            self.mean_F = 0.9 * self.mean_F + 0.1 * float(np.mean(f ** 2) / np.mean(f))
            self.mean_CR = 0.9 * self.mean_CR + 0.1 * float(np.mean(cr))


def experiment(full=False, release=False):
    path = Path("tmp/pareto_exp.dll").resolve()
    rust = native_sorter(path)
    kernel = ctypes.CDLL(str(path)).successful_trials
    kernel.argtypes = [ctypes.c_void_p, ctypes.c_size_t] * 2 + [ctypes.c_size_t, ctypes.c_void_p]
    kernel.restype = None
    variants = ("python", "sort", "sort_adapt")
    problems = ("zdt1", "zdt4", "zdt6")
    generations = 30
    if full or release:
        from offspring import ScalarCauchy, crossover
        variants = ("python", "sort_adapt", "offspring")
        problems = ("zdt1", "zdt2", "zdt3", "zdt4", "zdt6")
        generations = 100
    if release:
        from oade_nsga2 import OADE_NSGAII as ProductionSolver, _native
        if _native.library is None:
            raise RuntimeError('Build the production Rust DLL before comparing releases')
        variants = ('python', 'offspring', 'release')
    rows = []
    from itertools import permutations
    for problem in problems:
        for seed, order in enumerate(permutations(variants), 42):
            traces = []
            for variant in order:
                prob = get_problem(problem)
                wrapper = ProblemWrapper(prob)
                evaluations = 0

                def evaluate(x):
                    nonlocal evaluations
                    evaluations += len(x)
                    return prob.evaluate(x)

                wrapper.evaluate = evaluate
                cls = NativeAdaptation if variant in ("sort_adapt", "offspring") else OADE_NSGAII
                if variant == 'release':
                    cls = ProductionSolver
                solver = cls(wrapper, 100, generations, seed=seed)
                solver.kernel = kernel
                trace = []
                audit_time = 0.0

                def checkpoint(*_):
                    nonlocal audit_time
                    start = perf_counter()
                    digest = hashlib.sha256()
                    for field in ("X", "F", "rank", "crowding_dist"):
                        digest.update(np.asarray([getattr(i, field) for i in solver.population]).tobytes())
                    trace.append((digest.digest(), evaluations, solver.prob_de, solver.mean_F, solver.mean_CR))
                    audit_time += perf_counter() - start

                with ExitStack() as patches:
                    patches.enter_context(patch.object(selection, "fast_non_dominated_sort", reference if variant == "python" else rust))
                    if variant == "offspring":
                        patches.enter_context(patch.object(operators, "cauchy", ScalarCauchy))
                        patches.enter_context(patch.object(operators, "_sbx_crossover", crossover))
                    start = perf_counter()
                    final = solver.run(checkpoint)
                    elapsed = perf_counter() - start - audit_time
                traces.append(trace)
                rows.append(dict(problem=problem, seed=seed, variant=variant, seconds=elapsed,
                                 evaluations=evaluations, igd=float(IGD(prob.pareto_front())(final)),
                                 hv=float(HV(ref_point=np.array([1.1, 1.1]))(final))))
            if not (len(traces[0]) == generations and traces[0] == traces[1] == traces[2]):
                raise AssertionError((problem, seed))
        print(problem, {v: round(float(np.median([r["seconds"] for r in rows
              if r["problem"] == problem and r["variant"] == v])), 4) for v in variants}, flush=True)
    Path(__file__).with_name("release_comparison.json" if release else "full_comparison.json" if full else "comparison.json").write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--full", action="store_true")
    parser.add_argument('--release', action='store_true')
    args = parser.parse_args()
    experiment(args.full, args.release)

