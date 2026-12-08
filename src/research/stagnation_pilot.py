"""Research-only ZDT pilot. Run with PYTHONPATH=src and python -m research.stagnation_pilot."""
import csv
from time import perf_counter
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np
from nsga2.runner import run as run_nsga2
from pymoo.indicators.hv import HV
from pymoo.indicators.igd import IGD
from pymoo.problems import get_problem

from oade_nsga2 import OADE_NSGAII as StandardOADE
from oade_nsga2.core import Individual, ProblemWrapper
from shared.contracts import AlgorithmSpec
from shared.evaluation import BudgetedProblem, EvaluationBudgetExceeded, validate_result
from shared.fronts import non_dominated_xy
from shared.population import make_initial_population


class WindowDetector(StandardOADE):
    def run(self, progress_callback=None):
        self.window = deque(maxlen=self.stagnation_patience + 1)
        self.best_hv = 0.0
        self.triggers = 0
        return super().run(progress_callback)

    def _check_and_handle_stagnation(self, counter, previous):
        f = np.array([ind.F for ind in self.population])
        if previous is None:
            # Fixed scales from common initialization; the true front is unavailable to the detector.
            self.scale = np.maximum(f.max(axis=0), 1e-12)
            self.indicator = HV(ref_point=np.full(self.n_obj, 1.1))
        self.best_hv = max(self.best_hv, self.indicator(f / self.scale))
        self.window.append(self.best_hv)
        if len(self.window) == self.window.maxlen and self.best_hv - self.window[0] < self.stagnation_tolerance:
            x = np.array([ind.X for ind in self.population])
            spread = x.std(axis=0) / (self.xu - self.xl)
            self.low = np.flatnonzero(spread < self.diversity_threshold)
            if len(self.low) > self.n_var / 2:
                self.triggers += 1
                self._adaptive_restart()
                self.window.clear()
                self.window.append(self.best_hv)
        return 0, self.best_hv


class SparseProbe(WindowDetector):
    def run(self, progress_callback=None):
        self.parents = []
        self.probes = 0
        return super().run(progress_callback)

    def _adaptive_restart(self):
        front = sorted((p for p in self.population if p.rank == 1), key=lambda p: p.F[0])
        slots = max(1, self.pop_size // 10)
        self.parents = [front[i] for i in np.linspace(0, len(front)-1, slots, dtype=int)]

    def _create_one_child(self, idx, neighbor_indices):
        if not self.parents:
            return super()._create_one_child(idx, neighbor_indices)
        child = Individual()
        child.creation_mode = "sparse"
        child.X = self.parents.pop().X.copy()
        dims = np.random.choice(self.low, np.random.randint(1, min(2, len(self.low))+1), replace=False)
        child.X[dims] = np.random.uniform(self.xl[dims], self.xu[dims])
        self.probes += 1
        return child


class NullRecorder:
    rows = ()

    def record(self, n_eval, objectives):
        pass


def trial(task, *, hv_tolerance=None, solver_class=None, timed=False):
    name, seed, method = task
    problem = get_problem(name)
    size, cap = 100, 20000
    triggers = probes = 0
    if method == "NSGA2":
        spec = AlgorithmSpec(method, "pymoo", {}, sampling="initial_population")
        outcome = run_nsga2(spec, problem, size, cap, make_initial_population(problem, size, seed), seed, NullRecorder())
        seconds = outcome.runtime_seconds
        x, f, used = outcome.x, outcome.f, outcome.n_eval
    else:
        counted = BudgetedProblem(problem, cap)
        cls = solver_class or {"OADE": StandardOADE, "detector": WindowDetector, "sparse": SparseProbe}[method]
        solver = cls(ProblemWrapper(counted), size, cap, seed=seed)
        if hv_tolerance is not None:
            if cls not in (WindowDetector, SparseProbe):
                raise ValueError("HV tolerance applies only to research detectors")
            solver.stagnation_tolerance = hv_tolerance
        start = perf_counter()
        try:
            solver.run()
        except EvaluationBudgetExceeded:
            pass
        seconds = perf_counter() - start
        x, f = non_dominated_xy(np.array([p.X for p in solver.population]), np.array([p.F for p in solver.population]))
        used = counted.n_eval
        triggers = getattr(solver, "triggers", "")
        probes = getattr(solver, "probes", 0)
    assert validate_result(x, f, problem).valid and np.allclose(problem.evaluate(x), f)
    reference = problem.pareto_front(1000, use_cache=False)
    assert reference.shape == (1000, 2)
    row = dict(problem=name, seed=seed, method=method, evaluations=used, triggers=triggers,
                probes=probes, igd=IGD(reference)(f), hv=HV(ref_point=[1.1, 1.1])(f))
    if timed:
        row["seconds"] = seconds
    return row


if __name__ == "__main__":
    tasks = product(["zdt4", "zdt6"], range(101, 113), ["NSGA2", "OADE", "detector", "sparse"])
    path = Path(__file__).with_name("stagnation_pilot_results.csv")
    with ProcessPoolExecutor(max_workers=4) as pool, path.open("w", newline="") as output:
        for index, row in enumerate(pool.map(trial, tasks)):
            if index == 0:
                writer = csv.DictWriter(output, fieldnames=list(row))
                writer.writeheader()
            writer.writerow(row)
            output.flush()



