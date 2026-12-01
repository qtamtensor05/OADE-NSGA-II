"""Optional Windows x64 kernels. All array storage is owned by NumPy."""
import ctypes
from pathlib import Path

import numpy as np


def _load():
    path = Path(__file__).with_name("oade_v1.dll")
    if not path.is_file():
        return None
    library = ctypes.CDLL(str(path))
    pointer = ctypes.c_void_p
    size = ctypes.c_size_t
    library.pareto_sort.argtypes = [pointer, size, size, pointer, pointer, pointer, pointer]
    library.successful_trials.argtypes = [pointer, size, pointer, size, size, pointer]
    library.pareto_sort.restype = library.successful_trials.restype = None
    return library


library = _load()


def sort_fronts(population, values):
    values = np.ascontiguousarray(values)
    n, m = values.shape
    edges = np.empty((n, n), dtype=np.uint8)
    indegree = np.zeros(n, dtype=np.uintp)
    order = np.empty(n, dtype=np.uintp)
    ranks = np.empty(n, dtype=np.uintp)
    library.pareto_sort(values.ctypes.data, n, m, edges.ctypes.data,
                        indegree.ctypes.data, order.ctypes.data, ranks.ctypes.data)
    fronts = []
    for index in order:
        rank = int(ranks[index])
        if rank > len(fronts):
            fronts.append([])
        population[index].rank = rank
        fronts[-1].append(population[index])
    return fronts


def success_flags(pool, trials):
    candidates = np.asarray([ind.F for ind in trials])
    if (library is not None and pool.dtype == candidates.dtype == np.float64
            and pool.ndim == candidates.ndim == 2 and pool.shape[1] == candidates.shape[1]):
        pool = np.ascontiguousarray(pool)
        candidates = np.ascontiguousarray(candidates)
        flags = np.empty(len(trials), dtype=np.uint8)
        library.successful_trials(pool.ctypes.data, len(pool), candidates.ctypes.data,
                                  len(trials), pool.shape[1], flags.ctypes.data)
        return flags
    return [not np.any(np.all(pool <= ind.F, axis=1) & np.any(pool < ind.F, axis=1))
            for ind in trials]
