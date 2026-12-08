"""Five-objective polling, coordinate repair and directional survival."""
import numpy as np
from pymoo.util.nds.non_dominated_sorting import NonDominatedSorting
from scipy.special import ndtri
from scipy.stats import qmc


class FiveObjectivePolicy:
    def __init__(self, n_var):
        self.invariant = np.zeros((n_var, 2), dtype=bool)
        self.isolated = np.zeros(n_var, dtype=bool)
        self.repair_values = np.zeros(n_var)
        samples = qmc.Sobol(5, scramble=True, seed=175).random_base2(9)
        directions = np.abs(ndtri(samples))
        self.directions = directions / np.linalg.norm(directions, axis=1)[:, None]

    def prepare_child(self, solver, child, idx):
        if child.creation_mode == "transfer" and idx % 2 == 0:
            free = ~solver.learned
            child.X[free] = np.random.uniform(solver.xl[free], solver.xu[free])
        if idx % 4 and child.creation_mode != "poll" and self.isolated.any() and not self.invariant.any():
            child.X[self.isolated] = self.repair_values[self.isolated]

    def update_poll(self, solver, offspring):
        polls = [c for c in offspring if c.creation_mode == "poll"]
        if not polls:
            return
        options = [solver.anchor, *polls]
        dim = solver.poll_dimension
        f = np.asarray([c.F for c in options])
        norms = np.column_stack((np.linalg.norm(f, ord=1, axis=1), np.linalg.norm(f, axis=1)))
        relative = norms / np.maximum(norms[0], 1e-12)
        if np.min(np.ptp(relative, axis=0)) <= 1e-7:
            solver.learned[dim] = False
        else:
            score = relative.max(axis=1)
            i = int(score.argmin())
            if score[i] < 1 - 1e-10:
                solver.anchor = options[i]
                solver.learned[dim] = True

        if len(polls) >= 2:
            radii = norms[1:]
            spread = np.ptp(radii, axis=0) / np.maximum(radii.max(axis=0), 1e-12)
            movement = np.linalg.norm(np.ptp(f[1:], axis=0)) / max(radii[:, 1].max(), 1e-12)
            self.invariant[dim] = (movement > .03) & (spread < 1e-7)

        active = np.ptp(f, axis=0) > 1e-9 * np.maximum(1., np.abs(f).max(axis=0))
        self.isolated[dim] = active.sum() == 1
        if self.isolated[dim]:
            best = np.argmin(f[:, active].ravel())
            self.repair_values[dim] = options[best].X[dim]

    def filter_population(self, population, size):
        if len(population) <= size:
            return population
        votes = self.invariant.sum(axis=0)
        if votes.max() > 0:
            order = int(np.argmax(votes)) + 1
            radii = np.linalg.norm([c.F for c in population], ord=order, axis=1)
            cutoff = max(radii.min() * 1.03, np.partition(radii, size - 1)[size - 1])
            return [c for c, radius in zip(population, radii) if radius <= cutoff]
        if not self.isolated.any():
            return population
        f = np.asarray([c.F for c in population])
        idx = NonDominatedSorting().do(f, only_non_dominated_front=True)
        if len(idx) <= size:
            return population
        values = f[idx]
        normalized = (values-values.min(axis=0))/np.maximum(np.ptp(values,axis=0),1e-12)
        lengths = np.min((1.1-normalized)[:,None,:] / self.directions, axis=2)**5
        selected = list(dict.fromkeys(normalized.argmin(axis=0).tolist()))
        covered = lengths[selected].max(axis=0)
        available = np.ones(len(idx),dtype=bool)
        available[selected] = False
        closest = np.full(len(idx), np.inf)
        for i in selected:
            closest = np.minimum(closest, np.linalg.norm(normalized-normalized[i],axis=1))
        while len(selected) < size:
            gains = np.maximum(lengths-covered,0.).sum(axis=1)
            score = gains if gains[available].max() > 1e-12 else closest
            i = int(np.argmax(np.where(available, score, -np.inf)))
            selected.append(i)
            available[i] = False
            covered = np.maximum(covered,lengths[i])
            closest = np.minimum(closest,np.linalg.norm(normalized-normalized[i],axis=1))
        return [population[idx[i]] for i in selected]
