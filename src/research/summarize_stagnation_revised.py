"""Verify rerun determinism and summarize tuning and held-out seed blocks separately."""
import csv
from pathlib import Path
import numpy as np


def read(name):
    with Path(__file__).with_name(name).open() as stream:
        return {(r["problem"], int(r["seed"]), r["method"]): r for r in csv.DictReader(stream)}


if __name__ == "__main__":
    rows = read("stagnation_revised_results.csv")
    original = read("stagnation_pilot_results.csv")
    assert len(rows) == 288 and all(rows[k] == v for k, v in original.items())
    for problem in ("zdt4", "zdt6"):
        for start in (101, 113):
            print(problem, start)
            for method in ("OADE", "NSGA2", "detector", "sparse", "detector_v2", "sparse_v2"):
                runs = [rows[problem, s, method] for s in range(start, start + 12)]
                metrics = np.array([[float(r[k]) for k in ("igd", "hv")] for r in runs])
                if method == "OADE":
                    baseline = metrics
                diff = metrics - baseline
                samples = np.random.default_rng(42).integers(12, size=(20000, 12))
                ci = np.quantile(diff[samples].mean(axis=1), [.025,.975], axis=0)
                print(method, "mean", metrics.mean(axis=0), "p90 IGD", np.quantile(metrics[:,0], .9),
                      "triggers", sum(int(r["triggers"] or 0) for r in runs),
                      "CI", ci.round(7).tolist())
    for k,r in rows.items():
        if k[:2] == ("zdt4",112):
            print(r)
