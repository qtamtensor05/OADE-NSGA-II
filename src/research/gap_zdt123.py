"""Serial, counterbalanced timing benchmark for the frozen GapSearch configuration."""
import csv
from itertools import permutations
from pathlib import Path

from .coordinate_search import GapSearch
from .stagnation_pilot import trial


if __name__ == "__main__":
    orders = list(permutations(("gap", "NSGA2", "OADE")))
    path = Path(__file__).with_name("gap_zdt123.csv")
    with path.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["problem", "seed", "method", "evaluations", "igd", "hv", "seconds"],
                                extrasaction="ignore")
        writer.writeheader()
        for index, seed in enumerate(range(301, 331)):
            for offset, problem in enumerate(("zdt1", "zdt2", "zdt3")):
                for method in orders[(index + offset) % 6]:
                    row = trial((problem, seed, method), solver_class=GapSearch if method == "gap" else None, timed=True)
                    writer.writerow(row)
                    stream.flush()
