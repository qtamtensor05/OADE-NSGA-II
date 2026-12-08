"""Summarize the coordinate study and paired bootstrap differences on held-out seeds."""
import csv
from pathlib import Path
import numpy as np


def summarize(stage, methods, seeds):
    path = Path(__file__).with_name(f"coordinate_{stage}.csv")
    with path.open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == len(methods) * len(seeds) * 2
    for problem in ("zdt4", "zdt6"):
        print(stage, problem)
        metrics = {}
        for method in methods:
            block = sorted((r for r in rows if r["method"] == method and r["problem"] == problem),
                           key=lambda r: int(r["seed"]))
            assert [int(r["seed"]) for r in block] == list(seeds)
            fe = np.array([int(r["evaluations"]) for r in block])
            assert fe.max() <= 20000
            data = np.array([[float(r["igd"]), float(r["hv"])] for r in block])
            metrics[method] = data
            print(method, "mean", data.mean(axis=0), "p90/max IGD", np.quantile(data[:, 0], [.9, 1]),
                  "FE range", (fe.min(), fe.max()))
        if stage == "confirm":
            for baseline in ("NSGA2", "OADE"):
                diff = metrics["gap"] - metrics[baseline]
                indices = np.random.default_rng(42).integers(len(diff), size=(20000, len(diff)))
                ci = np.quantile(diff[indices].mean(axis=1), [.025, .975], axis=0)
                print("gap minus", baseline, "wins", ((diff[:,0]<0).sum(), (diff[:,1]>0).sum()),
                      "95% paired bootstrap IGD/HV", ci.tolist())


if __name__ == "__main__":
    summarize("tune", ["coordinate", "gap", "larger"], range(101, 113))
    summarize("confirm", ["NSGA2", "OADE", "gap"], range(301, 331))
