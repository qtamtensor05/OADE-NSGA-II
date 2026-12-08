"""Research-only coordinate polling, transfer, and front-gap interpolation."""
import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np
from oade_nsga2 import OADE_NSGAII as StandardOADE
from oade_nsga2.core import Individual
from .stagnation_pilot import trial


def candidate(x, mode):
    child = Individual()
    child.X = x.copy()
    child.creation_mode = mode
    return child


class CoordinateSearch(StandardOADE):
    poll_size = 16
    transfer_size = 24
    gap_size = 0

    def _build_initial_population(self):
        pop = super()._build_initial_population()
        self.anchor = pop[0]
        self.learned = np.zeros(self.n_var, dtype=bool)
        self.poll_dimension = -1
        self.order = np.random.permutation(self.n_var)
        return pop

    def _generate_offspring(self, gen):
        # Standard operators still supply the remaining population slots.
        dim = self.order[gen % self.n_var]
        self.poll_dimension = dim
        self.queue = []
        width = self.xu[dim] - self.xl[dim]
        count = self.poll_size
        offsets = np.random.uniform(-1, 1, count) * np.geomspace(.1, 1e-7, count)
        values = np.clip(self.anchor.X[dim] + width * offsets, self.xl[dim], self.xu[dim])
        n_global = count // 2
        values[:n_global] = self.xl[dim] + width * (np.arange(n_global) + np.random.rand(n_global)) / n_global
        values[-2:] = [self.xl[dim], self.xu[dim]]
        for value in values:
            child = candidate(self.anchor.X, "poll")
            child.X[dim] = value
            self.queue.append(child)
        for _ in range(self.transfer_size):
            parent = self.population[np.random.randint(self.pop_size)]
            child = candidate(parent.X, "transfer")
            child.X[self.learned] = self.anchor.X[self.learned]
            self.queue.append(child)
        self._append_gap_candidates()
        return super()._generate_offspring(gen)

    def _append_gap_candidates(self):
        if self.gap_size:
            front = sorted((p for p in self.population if p.rank == 1), key=lambda p: p.F[0])
            if len(front) >= 2:
                f = np.array([p.F for p in front])
                gaps = np.linalg.norm(np.diff(f, axis=0) / np.maximum(np.ptp(f, axis=0), 1e-12), axis=1)
                for i in np.argsort(gaps)[-self.gap_size:]:
                    self.queue.append(candidate((front[i].X + front[i+1].X) / 2, "gap"))

    def _create_one_child(self, idx, neighbors):
        if self.queue:
            return self.queue.pop()
        return super()._create_one_child(idx, neighbors)

    def _evaluate_unevaluated(self, offspring):
        super()._evaluate_unevaluated(offspring)
        best = self.anchor
        for child in offspring:
            if child.creation_mode == "poll" and np.all(child.F <= best.F) and np.any(child.F < best.F):
                best = child
        if best is not self.anchor:
            self.learned[self.poll_dimension] = True
            self.anchor = best


class GapSearch(CoordinateSearch):
    gap_size = 18


class LargerPoll(GapSearch):
    poll_size = 24
    transfer_size = 16


METHODS = {"coordinate": CoordinateSearch, "gap": GapSearch, "larger": LargerPoll}


def evaluate(task):
    return trial(task, solver_class=METHODS.get(task[2]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["tune", "confirm"])
    parser.add_argument("selected", nargs="?", choices=METHODS)
    args = parser.parse_args()
    if args.stage == "confirm" and args.selected is None:
        parser.error("confirm requires a selected candidate")
    seeds = range(101, 113) if args.stage == "tune" else range(301, 331)
    methods = list(METHODS) if args.stage == "tune" else ["NSGA2", "OADE", args.selected]
    path = Path(__file__).with_name(f"coordinate_{args.stage}.csv")
    with ProcessPoolExecutor(max_workers=4) as pool, path.open("w", newline="") as out:
        for i, row in enumerate(pool.map(evaluate, product(["zdt4", "zdt6"], seeds, methods))):
            if not i:
                writer = csv.DictWriter(out, fieldnames=list(row))
                writer.writeheader()
            writer.writerow(row)
            out.flush()
