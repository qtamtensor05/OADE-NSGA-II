"""Replay the 210 archived three-objective results via the official budgeted runner."""
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from .gap_dtlz2obj import DIMENSIONS, trial


def verify(row):
    actual = trial((row["problem"], int(row["seed"]), "GapSearch"), objectives=3)
    if actual["status"] != "ok" or row["status"] != actual["status"]:
        raise AssertionError((row, actual))
    for field in ("evaluations", "igd", "hv"):
        if actual[field] != float(row[field]):
            raise AssertionError((row, actual, field))


if __name__ == "__main__":
    with Path(__file__).with_name("gap_dtlz_many.csv").open() as stream:
        rows = [r for r in csv.DictReader(stream) if r["objectives"] == "3" and r["method"] == "GapSearch"]
    keys = {(r["problem"], int(r["seed"])) for r in rows}
    assert len(rows) == 210 and keys == {(name, seed) for name in DIMENSIONS for seed in range(301,331)}
    with ProcessPoolExecutor(max_workers=8) as pool:
        list(pool.map(verify, rows))
    print("210/210 official runs exactly match research IGD, HV, status and evaluation counts.")
