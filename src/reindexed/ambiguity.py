"""Ambiguity Resolution: choose A = (h,k,l) or B = T(h,k,l) for every frame.

EM over the binary choice per frame against a leave-one-out merge of the
other frames; scores by cosine similarity and rank correlation, with a
confidence per frame. No external reference data.

In:  per-frame intensity tables, operator T
Out: per-frame decision (A/B), confidence, scores
"""


def resolve(tables, operator, max_iter=50):
    raise NotImplementedError
