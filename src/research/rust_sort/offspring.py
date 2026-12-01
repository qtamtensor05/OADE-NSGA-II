"""Experimental offspring operators for the fixed float64 OADE solver."""
import numpy as np
from scipy.stats import cauchy


class ScalarCauchy:
    @staticmethod
    def rvs(*, loc, scale):
        # Same uniform draw and standard quantile as the installed SciPy sampler.
        # This experimental shortcut depends on SciPy's internal quantile method.
        return scale * cauchy._ppf(np.random.uniform()) + loc


def crossover(x1, x2, xl, xu, n_var, eta_c):
    child = x1.copy()
    active = np.flatnonzero((np.random.rand(n_var) <= 0.5) & (np.abs(x1 - x2) > 1e-14))
    if not active.size:
        return child
    a, b = x1[active], x2[active]
    low, high = np.minimum(a, b), np.maximum(a, b)
    lower, upper = xl[active], xu[active]
    width = high - low
    u = np.random.rand(active.size)
    beta = 1.0 + 2.0 * (low - lower) / width
    alpha = 2.0 - beta ** (-(eta_c + 1.0))
    product = u * alpha
    left = u <= 1.0 / alpha
    right = ~left
    power = 1.0 / (eta_c + 1.0)
    factor = np.empty_like(u)
    factor[left] = product[left] ** power
    factor[right] = (1.0 / (2.0 - product[right])) ** power
    child[active] = np.clip(0.5 * (low + high - factor * width), lower, upper)
    return child
