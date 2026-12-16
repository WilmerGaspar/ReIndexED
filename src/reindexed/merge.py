"""Physics-aware Merging: unique hkl list with sigma.

Lorentz/precession correction, robust per-frame scaling, flags for dynamical
frames near zone axes. Friedel merging by default; Laue merging only if the
organisers confirm it is allowed.

In:  reindexed per-frame tables
Out: merged table (hkl, I, sigma, multiplicity)
"""


def merge(tables, decisions, laue=False):
    raise NotImplementedError
