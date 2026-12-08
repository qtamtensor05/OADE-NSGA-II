"""Paired affine sensitivity study. Run with PYTHONPATH=src from the repository."""
import csv
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np
from pymoo.indicators.hv import HV
from pymoo.indicators.igd import IGD
from pymoo.problems import get_problem
from oade_nsga2.runner import run as original
from oade_nsga2_gapsearch.runner import run as gapsearch
from shared.contracts import AlgorithmSpec
from shared.evaluation import validate_result
from shared.population import make_initial_population
from .benchmarking.runner import reference_front
from .gap_dtlz2obj import DIMENSIONS
from .stagnation_pilot import NullRecorder

ROOT = Path(__file__).parent
SHIFT = np.array([-2., -1., 0., 1., 2.])
SCALE = np.array([.1, .5, 1., 2., 10.])
TRANSFORMS = {"identity": (1., 0.), "shift": (1., SHIFT), "uniform": (10., 0.),
              "scale": (SCALE, 0.), "combined": (SCALE, SHIFT)}
METHODS = ("OADE", "GapSearch")
SEEDS = range(301, 331)


class AffineObjectives:
    def __init__(self, problem, scale, shift):
        self.problem, self.scale, self.shift = problem, scale, shift
        self.xl, self.xu = problem.xl, problem.xu
        self.n_var, self.n_obj = problem.n_var, problem.n_obj

    def evaluate(self, x):
        return self.problem.evaluate(x) * self.scale + self.shift


def trial(task):
    name, seed, scenario, method = task
    problem = get_problem(name, n_obj=5, n_var=DIMENSIONS[name]+3)
    scale, shift = TRANSFORMS[scenario]
    transformed = AffineObjectives(problem, scale, shift)
    solver, runner = (gapsearch, "local_oade_gapsearch") if method == "GapSearch" else (original, "local_oade")
    spec = AlgorithmSpec(method, runner, {})
    initial = make_initial_population(problem, 100, seed)
    out = solver(spec, transformed, 100, 20000, initial, seed, NullRecorder())
    f = problem.evaluate(out.x)
    np.testing.assert_allclose(f*scale+shift, out.f, rtol=1e-12, atol=1e-12)
    assert 100 <= out.n_eval <= 20000
    status = validate_result(out.x, f, problem)
    ref = reference_front(problem, {"name":name})
    # In the identity case use stored F to permit exact comparison to archived metrics.
    scored = out.f if scenario == "identity" else f
    return dict(problem=name, seed=seed, scenario=scenario, method=method, evaluations=out.n_eval,
                status=status.status, igd=IGD(ref)(scored) if status.valid else None,
                hv=HV(ref_point=ref.max(axis=0)+.1)(scored) if status.valid else None)


if __name__ == "__main__":
    path = ROOT / "affine_five_runs.csv"
    fields = ["problem","seed","scenario","method","evaluations","status","igd","hv"]
    existing = set()
    if path.exists():
        with path.open() as stream:
            for r in csv.DictReader(stream):
                existing.add((r["problem"], int(r["seed"]), r["scenario"], r["method"]))
    tasks = (t for t in product(DIMENSIONS, SEEDS, TRANSFORMS, METHODS) if t not in existing)
    with ProcessPoolExecutor(max_workers=8) as pool, path.open("a", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=fields)
        if out.tell() == 0:
            writer.writeheader()
        for result in pool.map(trial, tasks):
            writer.writerow(result)
            out.flush()
