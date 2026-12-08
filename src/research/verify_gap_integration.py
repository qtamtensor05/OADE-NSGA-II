"""Replay the archived GapSearch runs through the official budgeted OADE runner."""
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from pymoo.indicators.hv import HV
from pymoo.indicators.igd import IGD
from pymoo.problems import get_problem
from oade_nsga2_gapsearch.runner import run
from shared.contracts import AlgorithmSpec
from .stagnation_pilot import NullRecorder


def replay(row):
    problem = get_problem(row["problem"])
    outcome = run(AlgorithmSpec("OADE_GapSearch", "local_oade_gapsearch", {}), problem, 100, 20000,
                  None, int(row["seed"]), NullRecorder())
    igd = IGD(problem.pareto_front(1000, use_cache=False))(outcome.f)
    hv = HV(ref_point=[1.1, 1.1])(outcome.f)
    actual = (outcome.n_eval, igd, hv)
    expected = (int(row["evaluations"]), float(row["igd"]), float(row["hv"]))
    if actual != expected:
        raise AssertionError((row["problem"], row["seed"], actual, expected))


if __name__ == "__main__":
    rows = []
    for name in ("gap_zdt123.csv", "coordinate_confirm.csv"):
        with Path(__file__).with_name(name).open() as stream:
            rows.extend(r for r in csv.DictReader(stream) if r["method"] == "gap")
    keys = {(r["problem"], int(r["seed"])) for r in rows}
    assert len(rows) == 150 and keys == {(p, s) for p in ("zdt1","zdt2","zdt3","zdt4","zdt6") for s in range(301,331)}
    with ProcessPoolExecutor(max_workers=4) as pool:
        list(pool.map(replay, rows))
    print("150/150 official runs exactly match archived IGD, HV and evaluation counts.")
