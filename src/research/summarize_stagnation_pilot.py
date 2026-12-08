"""Summarize matched pilot runs and paired changes relative to fixed OADE."""
import csv
from pathlib import Path

import numpy as np


def summarize(path):
    with path.open() as source:
        rows = list(csv.DictReader(source))
    for problem in ("zdt4", "zdt6"):
        groups = {}
        for method in ("NSGA2", "OADE", "detector", "sparse"):
            block = sorted((r for r in rows if r["problem"] == problem and r["method"] == method),
                           key=lambda r: int(r["seed"]))
            assert [int(r["seed"]) for r in block] == list(range(101, 113))
            data = np.array([[float(r[k]) for k in ("igd", "hv")] for r in block])
            groups[method] = data
            print(problem, method, "mean", data.mean(axis=0), "median IGD", np.median(data[:, 0]),
                  "P90 IGD", np.quantile(data[:, 0], .9), "activations",
                  sum(int(r["triggers"] or 0) for r in block) if method in ("detector", "sparse") else "-",
                  "FE", min(int(r["evaluations"]) for r in block), max(int(r["evaluations"]) for r in block))
        for method in ("detector", "sparse"):
            delta = groups[method] - groups["OADE"]
            draws = np.random.default_rng(42).integers(len(delta), size=(20000, len(delta)))
            ci = np.quantile(delta[draws].mean(axis=1), [.025, .975], axis=0)
            print(method, "wins IGD/HV", (delta[:, 0] < 0).sum(), (delta[:, 1] > 0).sum(),
                  "ties", (delta == 0).sum(axis=0), "paired mean delta CI", ci.tolist())


if __name__ == "__main__":
    summarize(Path(__file__).with_name("stagnation_pilot_results.csv"))
