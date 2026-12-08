"""OADE-GapSearch, derived from the fixed OADE-NSGA-II baseline."""
import numpy as np
from scipy.spatial.distance import cdist

from oade_nsga2 import Individual, OADE_NSGAII
from .five_objectives import FiveObjectivePolicy


def _gap_candidate(x: np.ndarray, mode: str) -> Individual:
    child = Individual()
    child.X = x.copy()
    child.creation_mode = mode
    return child


class OADEGapSearch(OADE_NSGAII):
    """Use GapSearch for two, three or five objectives and standard OADE otherwise."""

    poll_size = 16
    transfer_size = 24
    gap_size = 18

    def _build_initial_population(self):
        pop = super()._build_initial_population()
        if self.n_obj not in (2, 3, 5):
            return pop
        self.queue = []
        self.anchor = pop[0]
        self.learned = np.zeros(self.n_var, dtype=bool)
        self.poll_dimension = -1
        self.order = np.random.permutation(self.n_var)
        if self.n_obj == 5:
            self.five = FiveObjectivePolicy(self.n_var)
        return pop

    def _generate_offspring(self, gen):
        if self.n_obj not in (2, 3, 5):
            return super()._generate_offspring(gen)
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
            child = _gap_candidate(self.anchor.X, "poll")
            child.X[dim] = value
            self.queue.append(child)
        for _ in range(self.transfer_size):
            parent = self.population[np.random.randint(self.pop_size)]
            child = _gap_candidate(parent.X, "transfer")
            child.X[self.learned] = self.anchor.X[self.learned]
            self.queue.append(child)
        if self.n_obj in (3, 5):
            self._append_local_gap_candidates()
        elif self.gap_size:
            front = sorted((p for p in self.population if p.rank == 1), key=lambda p: p.F[0])
            if len(front) >= 2:
                f = np.array([p.F for p in front])
                gaps = np.linalg.norm(np.diff(f, axis=0) / np.maximum(np.ptp(f, axis=0), 1e-12), axis=1)
                for i in np.argsort(gaps)[-self.gap_size:]:
                    self.queue.append(_gap_candidate((front[i].X + front[i+1].X) / 2, "gap"))
        return super()._generate_offspring(gen)

    def _append_local_gap_candidates(self):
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
            self.queue.append(_gap_candidate((front[left[i]].X + front[right[i]].X) / 2, "gap"))
            # Spread the selected edges across the front within this generation.
            clearance = np.minimum(clearance, np.linalg.norm(midpoints - midpoints[i], axis=1))

    def _create_one_child(self, idx, neighbors):
        if self.n_obj in (2, 3, 5) and self.queue:
            child = self.queue.pop()
        else:
            child = super()._create_one_child(idx, neighbors)
        if self.n_obj == 5:
            self.five.prepare_child(self, child, idx)
        return child

    def _evaluate_unevaluated(self, offspring):
        super()._evaluate_unevaluated(offspring)
        if self.n_obj not in (2, 3, 5):
            return
        if self.n_obj == 5:
            self.five.update_poll(self, offspring)
            return
        best = self.anchor
        for child in offspring:
            if child.creation_mode == "poll" and np.all(child.F <= best.F) and np.any(child.F < best.F):
                best = child
        if best is not self.anchor:
            self.learned[self.poll_dimension] = True
            self.anchor = best

    def _fill_if_too_small(self, population):
        population = super()._fill_if_too_small(population)
        if self.n_obj == 5:
            return self.five.filter_population(population, self.pop_size)
        return population
