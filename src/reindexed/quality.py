"""Quality Gate: drop empty, saturated or unusable frames before indexing.

In:  raw frame (2D counts), Experiment
Out: QualityReport (keep/drop, spot count, background level, reason)
"""


def assess(frame, experiment):
    raise NotImplementedError
