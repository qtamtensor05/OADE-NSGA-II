"""Evaluate the revised HV gate on diagnostic and held-out seeds."""
import csv
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
from .stagnation_pilot import trial


def evaluate(task):
    problem, seed, method = task
    base = method.removesuffix("_v2")
    tolerance = .002 if method != base else None
    row = trial((problem, seed, base), hv_tolerance=tolerance)
    row["method"] = method
    return row


if __name__ == "__main__":
    methods = ["NSGA2", "OADE", "detector", "sparse", "detector_v2", "sparse_v2"]
    tasks = product(["zdt4", "zdt6"], range(101, 125), methods)
    path = Path(__file__).with_name("stagnation_revised_results.csv")
    with ProcessPoolExecutor(max_workers=4) as pool, path.open("w", newline="") as output:
        for index, row in enumerate(pool.map(evaluate, tasks)):
            if index == 0:
                writer = csv.DictWriter(output, fieldnames=list(row))
                writer.writeheader()
            writer.writerow(row)
            output.flush()
