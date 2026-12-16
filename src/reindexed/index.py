"""Geometric Indexing: orientation and hkl per spot from the cell metric alone.

Spot-pair / angle candidate search, TRIAD rotation, least-squares refinement
with a precession excitation penalty (tol = |g| tan(1 deg) + 0.012).

In:  spots (x, y, I), beam centre, Cell, Experiment
Out: Indexing (rotation R, hkl per spot, rms in px, number indexed)
"""


def find_spots(frame, experiment):
    raise NotImplementedError


def index_frame(spots, cell, experiment):
    raise NotImplementedError
