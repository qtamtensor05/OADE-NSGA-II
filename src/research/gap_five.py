"""Five-objective research candidates, with a disjoint DTLZ6 tuning block."""
import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np

from .gap_dtlz_many import LocalGapSearch
from .gap_dtlz2obj import DIMENSIONS, trial
from oade_nsga2 import OADE_NSGAII


class RadialPoll(LocalGapSearch):
    """Allow coordinate progress when both objective norms support the move."""
    def _evaluate_unevaluated(self, offspring):
        # All DTLZ objectives are nonnegative and use the same units. The score
        # is deliberately scoped to that setting; it is not translation invariant.
        OADE_NSGAII._evaluate_unevaluated(self, offspring)
        polls = [c for c in offspring if c.creation_mode == "poll"]
        if not polls:
            return
        options = [self.anchor, *polls]
        f = np.array([c.F for c in options])
        norms = np.column_stack((np.linalg.norm(f, ord=1, axis=1), np.linalg.norm(f, axis=1)))
        relative = norms / np.maximum(norms[0], 1e-12)
        # A constant norm across the line is evidence of a trade-off coordinate.
        if np.min(np.ptp(relative, axis=0)) <= 1e-7:
            self.learned[self.poll_dimension] = False
            return
        score = relative.max(axis=1)
        i = int(score.argmin())
        if score[i] < 1 - 1e-10:
            self.anchor = options[i]
            self.learned[self.poll_dimension] = True


class DiverseTransfer(RadialPoll):
    """Use half the transfer slots to sample new backgrounds for learned genes."""
    def _create_one_child(self, idx, neighbors):
        child = super()._create_one_child(idx, neighbors)
        if child.creation_mode == "transfer" and idx % 2 == 0:
            free = ~self.learned
            child.X[free] = np.random.uniform(self.xl[free], self.xu[free])
        return child


class ShellTransfer(DiverseTransfer):
    """Prefer near-radius survivors only after polls detect angular trade-offs."""
    radius_slack = .002

    def _build_initial_population(self):
        pop = super()._build_initial_population()
        self.invariant = np.zeros((self.n_var, 2), dtype=bool)
        return pop

    def _evaluate_unevaluated(self, offspring):
        super()._evaluate_unevaluated(offspring)
        polls = [c.F for c in offspring if c.creation_mode == "poll"]
        if len(polls) < 2:
            return
        f = np.asarray(polls)
        radii = np.column_stack((np.linalg.norm(f, ord=1, axis=1), np.linalg.norm(f, axis=1)))
        relative_range = np.ptp(radii, axis=0) / np.maximum(radii.max(axis=0), 1e-12)
        movement = np.linalg.norm(np.ptp(f, axis=0)) / max(radii[:, 1].max(), 1e-12)
        self.invariant[self.poll_dimension] = (movement > .03) & (relative_range < 1e-7)

    def _fill_if_too_small(self, population):
        population = super()._fill_if_too_small(population)
        votes = self.invariant.sum(axis=0)
        if votes.max() == 0 or len(population) <= self.pop_size:
            return population
        order = int(np.argmax(votes)) + 1
        radii = np.linalg.norm([c.F for c in population], ord=order, axis=1)
        # Keep every candidate close to the best observed radius, and at least
        # N in total for the existing Pareto/crowding survivor selection.
        cutoff = max(radii.min() * (1 + self.radius_slack),
                     np.partition(radii, self.pop_size - 1)[self.pop_size - 1])
        return [c for c, radius in zip(population, radii) if radius <= cutoff]


class RelaxedShell(ShellTransfer):
    radius_slack = .03


CANDIDATES = {"old": LocalGapSearch, "radial": RadialPoll, "diverse": DiverseTransfer, "shell": ShellTransfer, "relaxed": RelaxedShell}


def evaluate(task):
    name, seed, method = task
    return trial(task, objectives=5, candidate_class=CANDIDATES.get(method))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("tune","screen","confirm","holdout"))
    parser.add_argument("selected", nargs="?", choices=tuple(CANDIDATES))
    args = parser.parse_args()
    if args.stage == "tune":
        tasks = product(["dtlz6"], range(501,513), ["OADE", "old", "radial", "diverse"])
    elif args.stage == "screen":
        tasks = product(["dtlz6"], range(501, 513), ["shell", "relaxed"])
    else:
        if not args.selected:
            parser.error("supply the candidate selected on tuning seeds")
        tasks = (product(DIMENSIONS, range(301,331), [args.selected]) if args.stage == "confirm"
                 else product(["dtlz6"], range(601,631), ["OADE", "old", args.selected]))
    path = Path(__file__).with_name(f"gap_five_{args.stage}.csv")
    with path.open("x",newline="") as stream, ProcessPoolExecutor(max_workers=8) as pool:
        writer=csv.DictWriter(stream, fieldnames=["problem","seed","method","evaluations","status","igd","hv"])
        writer.writeheader()
        for row in pool.map(evaluate,tasks):
            writer.writerow(row)
            stream.flush()
