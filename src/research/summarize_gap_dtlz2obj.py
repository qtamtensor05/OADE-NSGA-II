"""Calculate matched-seed Wilcoxon comparisons with one Holm family of 42 tests."""
import csv
from itertools import product
from pathlib import Path

import numpy as np
from scipy.stats import wilcoxon


def analyze():
    source = Path(__file__).with_name("gap_dtlz2obj.csv")
    with source.open() as stream:
        rows = list(csv.DictReader(stream))
    indexed = {(r["problem"], int(r["seed"]), r["method"]): r for r in rows}
    names = [f"dtlz{i}" for i in range(1, 8)]
    seeds = range(301, 331)
    methods = ("GDE3", "NSDE", "OADE", "GapSearch")
    assert len(rows) == len(indexed) == 840 and set(indexed) == set(product(names, seeds, methods))
    assert all(100 <= int(r["evaluations"]) <= 20000 for r in rows)
    comparisons = []
    for name, baseline, metric in product(names, methods[:-1], ("igd", "hv")):
        pairs = [(indexed[name, s, "GapSearch"], indexed[name, s, baseline]) for s in seeds]
        d = np.array([float(a[metric])-float(b[metric]) for a,b in pairs if a["status"] == b["status"] == "ok"])
        assert len(d) and np.isfinite(d).all()
        better = d < 0 if metric == "igd" else d > 0
        comparisons.append(dict(problem=name, baseline=baseline, metric=metric, n=len(d),
                                gap_wins=int(better.sum()), ties=int((d == 0).sum()), median_delta=np.median(d),
                                p=wilcoxon(d).pvalue if np.any(d) else 1.))
    p = np.array([r["p"] for r in comparisons])
    order = np.argsort(p)
    for i, adjusted in zip(order, np.minimum(1, np.maximum.accumulate(p[order] * np.arange(len(p), 0, -1)))):
        comparisons[i]["p_holm"] = adjusted
    with source.with_name("gap_dtlz2obj_paired.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(comparisons[0]))
        writer.writeheader()
        writer.writerows(comparisons)


if __name__ == "__main__":
    analyze()
