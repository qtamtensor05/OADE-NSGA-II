"""Replay the original detector and record both gate inputs before every decision."""
import csv
from pathlib import Path

import numpy as np
from .stagnation_pilot import WindowDetector, BudgetedProblem, ProblemWrapper, EvaluationBudgetExceeded, get_problem


class TracedDetector(WindowDetector):
    def _check_and_handle_stagnation(self, counter, previous):
        spread = np.std([p.X for p in self.population], axis=0) / (self.xu-self.xl)
        oldest = self.window[0] if len(self.window) == self.stagnation_patience else None
        if len(self.window) == self.window.maxlen:
            oldest = self.window[1]
        before = self.triggers
        result = super()._check_and_handle_stagnation(counter, previous)
        self.rows.append(dict(seed=self.seed, generation=len(self.history), gain=None if oldest is None else self.best_hv-oldest,
                              low=sum(spread < self.diversity_threshold), trigger=self.triggers-before,
                              **{f"x{i+1}": v for i,v in enumerate(spread)}))
        return result


if __name__ == "__main__":
    path = Path(__file__).with_name("stagnation_trace.csv")
    with path.open("w", newline="") as out:
        writer = None
        for seed in (112,101,102,103,105,107,108,110):
            model = TracedDetector(ProblemWrapper(BudgetedProblem(get_problem("zdt4"),20000)),100,20000,seed=seed)
            model.rows = []
            try:
                model.run()
            except EvaluationBudgetExceeded:
                pass
            if writer is None:
                writer = csv.DictWriter(out, fieldnames=list(model.rows[0]))
                writer.writeheader()
            writer.writerows(model.rows)
            eligible = [r for r in model.rows if r["gain"] is not None and r["low"] > 5]
            print(seed,len(eligible),min(r["gain"] for r in eligible), [(r["generation"],round(r["gain"],6),r["low"]) for r in eligible if r["trigger"] or (seed==112 and r["generation"]%10==0)])
