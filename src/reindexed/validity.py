"""Validity Layer: every number with an error bar.

CC1/2, bootstrap of each A/B decision, chance-corrected reliability flags
(hit - chance) / (1 - chance), completeness from the monoclinic theta
factorisation (blind to A/B, used only for completeness).

In:  per-frame decisions, merged table, Cell
Out: QualityReport (global metrics + per-frame flags)
"""


def report(decisions, merged, cell):
    raise NotImplementedError
