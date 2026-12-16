"""Claude Agent: orchestrates the run.

Reads the quality report, re-runs low-confidence frames with other
parameters, drafts the per-frame report and summary text. Valency MCP is used
for literature citations. Requires the optional extra: pip install -e ".[agent]".
"""


def supervise(report, rerun):
    raise NotImplementedError
