"""Run from repo root after build.ps1, with PYTHONPATH=src."""
import ctypes
from pathlib import Path
from statistics import median
from time import perf_counter
from unittest.mock import patch

import numpy as np
from pymoo.problems import get_problem
from baseline import control
from oade_control import selection
from oade_control.algorithm import OADE_NSGAII
from oade_control.core import ProblemWrapper

reference = selection.fast_non_dominated_sort


def native_sorter(path):
    kernel = ctypes.CDLL(str(path.resolve())).pareto_sort
    kernel.restype = None
    kernel.argtypes = ([ctypes.c_void_p] + [ctypes.c_size_t] * 2
                       + [ctypes.c_void_p] * 4)

    def sort(population):
        if not population:
            return []
        f = np.ascontiguousarray([ind.F for ind in population], dtype=np.float64)
        n, m = f.shape
        edges = np.empty((n, n), dtype=np.uint8)
        indegree = np.zeros(n, dtype=np.uintp)
        order = np.empty(n, dtype=np.uintp)
        ranks = np.empty(n, dtype=np.uintp)
        kernel(f.ctypes.data, n, m, edges.ctypes.data, indegree.ctypes.data,
               order.ctypes.data, ranks.ctypes.data)
        fronts = []
        for i in order:
            rank = int(ranks[i])
            if rank > len(fronts):
                fronts.append([])
            population[i].rank = rank
            fronts[-1].append(population[i])
        return fronts

    return sort


def run(sort, seed):
    solver = OADE_NSGAII(ProblemWrapper(get_problem("zdt1")), 100, 30, seed=seed)
    times = {}
    def timed(name, fn):
        def call(*args):
            start = perf_counter()
            result = fn(*args)
            times[name] = times.get(name, 0) + perf_counter() - start
            return result
        return call
    # Offspring includes any evaluations from OBL; evaluate times can overlap.
    solver._generate_offspring = timed("offspring", solver._generate_offspring)
    solver.problem.evaluate = timed("evaluate", solver.problem.evaluate)
    with patch.object(selection, "fast_non_dominated_sort", timed("sort", sort)):
        start = perf_counter()
        solver.run()
        times["total"] = perf_counter() - start
    return solver.history, times


if __name__ == "__main__":
    rust = native_sorter(Path("tmp/pareto_exp.dll"))
    def checked(population):
        expected = reference(population)
        ranks = [ind.rank for ind in population]
        actual = rust(population)
        assert actual == expected and ranks == [ind.rank for ind in population]
        return actual

    baseline, _ = run(checked, 42)
    samples = {"python": [], "rust": []}
    for pos, seed in enumerate([42, 43, 44, 45, 46, 47]):
        backends = [("python", reference), ("rust", rust)]
        if pos % 2:
            backends.reverse()
        histories = []
        for name, sort in backends:
            history, times = run(sort, seed)
            samples[name].append(times)
            histories.append(history)
        np.testing.assert_array_equal(*histories)
    for name, rows in samples.items():
        print(name, {key: round(median(r[key] for r in rows), 5) for key in rows[0]})
