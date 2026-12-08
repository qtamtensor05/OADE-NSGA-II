"""Many-objective GapSearch: select sparse local edges in normalized objective space."""
import csv
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist

from .coordinate_search import CoordinateSearch, candidate
from .gap_dtlz2obj import DIMENSIONS, METHODS, trial


class LocalGapSearch(CoordinateSearch):
    gap_size = 18

    def _append_gap_candidates(self):
        front = [p for p in self.population if p.rank == 1]
        if len(front) < 2:
            return
        f = np.array([p.F for p in front])
        f = (f - f.min(axis=0)) / np.maximum(np.ptp(f, axis=0), 1e-12)
        distance = cdist(f, f)
        np.fill_diagonal(distance, np.inf)
        k = min(3, len(front) - 1)
        neighbors = np.argsort(distance, axis=1, kind="stable")[:, :k]
        edges = np.column_stack((np.repeat(np.arange(len(front)), k), neighbors.ravel()))
        left, right = np.unique(np.sort(edges, axis=1), axis=0).T
        midpoints = (f[left] + f[right]) / 2
        clearance = cdist(midpoints, f).min(axis=1)
        for _ in range(min(self.gap_size, len(left))):
            i = int(np.argmax(clearance))
            if clearance[i] <= 1e-12:
                break
            self.queue.append(candidate((front[left[i]].X + front[right[i]].X) / 2, "gap"))
            # Spread the selected edges across the front within this generation.
            clearance = np.minimum(clearance, np.linalg.norm(midpoints - midpoints[i], axis=1))


def evaluate(task):
    objectives, name, seed, method = task
    cls = LocalGapSearch if method == "GapSearch" else None
    return dict(objectives=objectives, **trial((name, seed, method), objectives=objectives, candidate_class=cls))


if __name__ == "__main__":
    path = Path(__file__).with_name("gap_dtlz_many.csv")
    tasks = product((3, 5), DIMENSIONS, range(301, 331), METHODS)
    with ProcessPoolExecutor(max_workers=8) as pool, path.open("x", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=["objectives","problem","seed","method","evaluations","status","igd","hv"])
        writer.writeheader()
        for row in pool.map(evaluate, tasks):
            writer.writerow(row)
            out.flush()
