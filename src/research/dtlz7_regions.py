"""Regional diagnostics for the 16 disconnected DTLZ7 components (five objectives)."""
import csv
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np
from pymoo.indicators.hv import HV
from scipy.spatial.distance import cdist
from scipy.optimize import brentq

from .gap_five import RelaxedShell
from .gap_dtlz2obj import trial

ROOT = Path(__file__).parent


def diagnostics(task, cls=None):
    seed, method = task
    row, x, f, ref = trial(("dtlz7", seed, method), objectives=5,
                           candidate_class=cls, return_front=True)
    axis = np.unique(ref[:, 0])
    first = axis[np.argmax(np.diff(axis))]
    height = lambda t: t * (1 + np.sin(3*np.pi*t))
    second = brentq(lambda t: height(t)-height(first), .6, .7)
    split = (first + second) / 2
    endpoint = axis.max()
    reference = ref.max(axis=0)+.1
    assigned = f[:, :4] >= split
    ref_bits = ref[:, :4] >= split
    inside = np.all((f[:, :4] <= first+1e-10) | ((f[:, :4]>=second-1e-10) & (f[:, :4]<=endpoint+1e-10)), axis=1)
    residual = f[:,4] - (10-height(f[:,:4]).sum(axis=1))
    assert residual.min() > -1e-8
    distances = cdist(ref, f).min(axis=1)
    records = []
    for bits in product((0,1),repeat=4):
        high = np.array(bits, dtype=bool)
        mask = np.all(assigned==high,axis=1)
        lo = np.r_[np.where(high,split,0.),0.]
        hi = np.r_[np.where(high,reference[:4],split),reference[-1]]
        # Intersect every dominated box with the slab, including cross-region domination.
        slab = HV(ref_point=hi)(np.maximum(f,lo))
        # Marginal loss on removing the points assigned to this component.
        rest = HV(ref_point=reference)(f[~mask]) if (~mask).any() else 0.
        records.append(dict(seed=seed,method=method,region="".join(map(str,bits)),
                            points=int(mask.sum()),inside=int((mask & inside).sum()),
                            slab_hv=slab,exclusive_hv=row["hv"]-rest,
                            regional_igd=distances[np.all(ref_bits==high,axis=1)].mean(),
                            residual_sum=residual[mask].sum(),total_hv=row["hv"]))
    assert np.isclose(sum(r["slab_hv"] for r in records), row["hv"],atol=1e-10,rtol=0)
    return records


def baseline(task):
    return diagnostics(task, RelaxedShell if task[1]=="relaxed" else None)


def write_regions(path, tasks, worker):
    with path.open("x",newline="") as out, ProcessPoolExecutor(max_workers=8) as pool:
        writer=None
        for records in pool.map(worker,tasks):
            if writer is None:
                writer=csv.DictWriter(out,fieldnames=list(records[0]))
                writer.writeheader()
            writer.writerows(records)
            out.flush()


if __name__ == "__main__":
    write_regions(ROOT/"dtlz7_regions_before.csv",product(range(301,331),("OADE","relaxed")),baseline)
