---
worth: no
where: src/lem/model/landing/merge.py:due
added: 2026-12-11
---
# The merge agent's merge is due while the pull request's newer text waits for GitHub

On an open pull request whose merge read says merge, Lem logs a decision and the edit of the text fails (text_waits set); lem land next gives merge by the merger and the merge goes through with the decision's line not yet on GitHub, since only merge_calls.calling reads text_waits, at base 53f98994d as at the tip; the line reaches the pull request at lem land merged

Seen outside the change by review round 2 of task pull-request-text-fits-github-limit (2026-12-11); the base commit has it.

Decided against: the owner's own call waits for the text, the board retries the edit at each look, and lem land merged adds the line, so the gap lasts only from the agent's merge to its bookkeeping
