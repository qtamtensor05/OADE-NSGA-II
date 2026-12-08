"""Paired two-objective DTLZ benchmark for integrated and pre-integration OADE."""
import csv
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np
import yaml
from pymoo.indicators.hv import HV
from pymoo.indicators.igd import IGD
from pymoo.problems import get_problem

from gde3.runner import run as gde3
from nsde.runner import run as nsde
from oade_nsga2.runner import run as oade
from oade_nsga2.core import ProblemWrapper
from oade_nsga2_gapsearch.runner import run as gapsearch
from research.benchmarking.runner import reference_front
from research.stagnation_pilot import NullRecorder
from shared.contracts import AlgorithmSpec
from shared.evaluation import BudgetedProblem, EvaluationBudgetExceeded, validate_result
from shared.fronts import non_dominated_xy
from shared.population import make_initial_population

DIMENSIONS = dict(zip((f"dtlz{i}" for i in range(1, 8)), (6, 11, 11, 11, 11, 11, 21)))
METHODS = ("GDE3", "NSDE", "OADE", "GapSearch")
ROOT = Path(__file__).resolve().parents[2]
RESULT = Path(__file__).with_name("gap_dtlz2obj.csv")


def trial(task, *, objectives=2, candidate_class=None, return_front=False):
    name, seed, method = task
    problem = get_problem(name, n_obj=objectives, n_var=DIMENSIONS[name] + objectives - 2)
    initial = make_initial_population(problem, 100, seed)
    if candidate_class is not None:
        counted = BudgetedProblem(problem, 20000)
        solver = candidate_class(ProblemWrapper(counted), 100, 20000, seed=seed)
        try:
            solver.run()
        except EvaluationBudgetExceeded:
            pass
        x, f = non_dominated_xy(np.array([p.X for p in solver.population]),
                                np.array([p.F for p in solver.population]))
        used = counted.n_eval
    else:
        config = {"OADE": "oade_nsga2", "GapSearch": "oade_gapsearch", "GDE3": "gde3", "NSDE": "nsde"}[method]
        spec = AlgorithmSpec(**yaml.safe_load((ROOT / f"config/algorithms/{config}.yaml").read_text()))
        runner = {"OADE": oade, "GapSearch": gapsearch, "GDE3": gde3, "NSDE": nsde}[method]
        out = runner(spec, problem, 100, 20000, initial, seed, NullRecorder())
        x, f, used = out.x, out.f, out.n_eval
    assert 100 <= used <= 20000 and np.allclose(problem.evaluate(x), f)
    validation = validate_result(x, f, problem)
    ref = reference_front(problem, {"name": name})
    row = dict(problem=name, seed=seed, method=method, evaluations=used, status=validation.status,
                igd=IGD(ref)(f) if validation.valid else None,
                hv=HV(ref_point=ref.max(axis=0) + .1)(f) if validation.valid else None)
    return (row, x, f, ref) if return_front else row


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=8) as pool, RESULT.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["problem","seed","method","evaluations","status","igd","hv"])
        writer.writeheader()
        for row in pool.map(trial, product(DIMENSIONS, range(301, 331), METHODS)):
            writer.writerow(row)
            stream.flush()
