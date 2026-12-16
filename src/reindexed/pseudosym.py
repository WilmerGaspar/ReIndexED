"""Pseudo-Symmetry Detector: find integer matrices M with M^T G M ~= G.

Derives the ambiguity operator from the metric tensor G instead of hard-coding
it. For aspirin it should return T = [[0,0,1],[0,-1,0],[1,0,0]], i.e.
(h,k,l) -> (l,-k,h).

In:  Cell
Out: list of (M, metric distortion), sorted
"""


def detect(cell, max_entry=1, tol=0.01):
    raise NotImplementedError
