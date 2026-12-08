"""Research candidates for convergence and coverage after coordinate polling."""
import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from itertools import product

import numpy as np
from scipy.special import ndtri
from scipy.stats import qmc
from pymoo.util.nds.non_dominated_sorting import NonDominatedSorting

from .dtlz7_regions import ROOT, diagnostics, write_regions
from .gap_five import RelaxedShell
from .gap_dtlz2obj import DIMENSIONS, trial


class CoordinateRepair(RelaxedShell):
    def _build_initial_population(self):
        pop = super()._build_initial_population()
        self.isolated = np.zeros(self.n_var, dtype=bool)
        self.repair_values = np.zeros(self.n_var)
        return pop

    def _evaluate_unevaluated(self, offspring):
        anchor_before = self.anchor
        super()._evaluate_unevaluated(offspring)
        options = [anchor_before, *(c for c in offspring if c.creation_mode == "poll")]
        f = np.asarray([c.F for c in options])
        active = np.ptp(f, axis=0) > 1e-9 * np.maximum(1., np.abs(f).max(axis=0))
        dim = self.poll_dimension
        if len(options) > 1:
            self.isolated[dim] = active.sum() == 1
            if self.isolated[dim]:
                best = np.argmin(f[:,active].ravel())
                self.repair_values[dim] = options[best].X[dim]

    def _create_one_child(self, idx, neighbors):
        child = super()._create_one_child(idx, neighbors)
        if self.isolated.any() and not self.invariant.any() and child.creation_mode != "poll":
            # Retain variable diversity in one quarter of the children.
            if idx % 4:
                child.X[self.isolated] = self.repair_values[self.isolated]
        return child


class DirectionalSurvival(CoordinateRepair):
    def _build_initial_population(self):
        pop = super()._build_initial_population()
        u = qmc.Sobol(self.n_obj, scramble=True, seed=175).random_base2(9)
        directions = np.abs(ndtri(u))
        self.directions = directions / np.linalg.norm(directions, axis=1)[:,None]
        return pop

    def _fill_if_too_small(self, population):
        population = super()._fill_if_too_small(population)
        if not self.isolated.any() or self.invariant.any() or len(population) <= self.pop_size:
            return population
        f = np.asarray([c.F for c in population])
        idx = NonDominatedSorting().do(f, only_non_dominated_front=True)
        if len(idx) <= self.pop_size:
            return population
        values = f[idx]
        normalized = (values-values.min(axis=0))/np.maximum(np.ptp(values,axis=0),1e-12)
        lengths = np.min((1.1-normalized)[:,None,:] / self.directions, axis=2)**self.n_obj
        selected = list(dict.fromkeys(normalized.argmin(axis=0).tolist()))
        covered = lengths[selected].max(axis=0)
        available = np.ones(len(idx),dtype=bool)
        available[selected] = False
        closest = np.full(len(idx), np.inf)
        for i in selected:
            closest = np.minimum(closest, np.linalg.norm(normalized-normalized[i],axis=1))
        while len(selected) < self.pop_size:
            gains = np.maximum(lengths-covered,0.).sum(axis=1)
            score = gains if gains[available].max() > 1e-12 else closest
            i = int(np.argmax(np.where(available, score, -np.inf)))
            selected.append(i)
            available[i] = False
            covered = np.maximum(covered,lengths[i])
            closest = np.minimum(closest,np.linalg.norm(normalized-normalized[i],axis=1))
        return [population[idx[i]] for i in selected]


MODELS = {"repair": CoordinateRepair, "directional": DirectionalSurvival}


def run(task):
    return trial(task, objectives=5, candidate_class=RelaxedShell if task[2]=="relaxed" else MODELS.get(task[2]))


def regions(task):
    return diagnostics(task, MODELS[task[1]])


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("stage",choices=("screen","confirm","regions","holdout"))
    parser.add_argument("method",nargs="?",choices=MODELS)
    args=parser.parse_args()
    if args.stage!="screen" and args.method is None:
        parser.error("supply a frozen method")
    if args.stage=="regions":
        write_regions(ROOT/"dtlz7_regions_after.csv",product(range(301,331),[args.method]),regions)
    else:
        names = DIMENSIONS if args.stage=="confirm" else ["dtlz7"]
        seeds = {"screen": range(701,709),"confirm":range(301,331),"holdout":range(801,831)}[args.stage]
        methods = MODELS if args.stage=="screen" else (["OADE","relaxed",args.method] if args.stage=="holdout" else [args.method])
        tasks=product(names,seeds,methods)
        with (ROOT/f"gap_coverage_{args.stage}.csv").open("x",newline="") as out, ProcessPoolExecutor(max_workers=8) as pool:
            writer=csv.DictWriter(out, fieldnames=["problem","seed","method","evaluations","status","igd","hv"])
            writer.writeheader()
            for row in pool.map(run,tasks):
                writer.writerow(row)
                out.flush()

