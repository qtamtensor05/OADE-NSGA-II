"""Deterministic finite reference sets for degenerate and disconnected DTLZ fronts."""
from itertools import product

import numpy as np
from scipy.optimize import brentq


def reference_front(problem, name):
    m = problem.n_obj
    if name in ("dtlz5", "dtlz6"):
        x = np.full((501, problem.n_var), 0.5 if name == "dtlz5" else 0.0)
        x[:, 0] = np.linspace(0, 1, len(x))
        return problem.evaluate(x)

    # On g=1 each coordinate must set a new record of t*(1+sin(3*pi*t)).
    # The second interval starts where the first peak is attained again.
    def height(t):
        return t * (1 + np.sin(3 * np.pi * t))

    def slope(t):
        angle = 3 * np.pi * t
        return 1 + np.sin(angle) + angle * np.cos(angle)

    first = brentq(slope, 0.2, 0.3)
    last = brentq(slope, 0.8, 0.9)
    restart = brentq(lambda t: height(t) - height(first), 0.6, 0.7)
    per_interval = {2: 100, 3: 12, 5: 4}[m]
    axis = np.r_[np.linspace(0, first, per_interval),
                 np.linspace(restart, last, per_interval + 1)[1:]]
    coordinates = np.array(list(product(axis, repeat=m - 1)))
    x = np.zeros((len(coordinates), problem.n_var))
    x[:, :m - 1] = coordinates
    return problem.evaluate(x)
