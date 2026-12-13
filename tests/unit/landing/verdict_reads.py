"""The merge agent's answers and reads of `docs/plans/2026-12-07-merge-question-gives-the-verdict-reason.md`
on `main` moved to 924d6c075. Nothing here reads
`merge_why` or another module of that change, so a test that takes its case from here starts on
the base commit too, and fails there at its own assertions."""

from lem.records.landing.propose import MergeRead
from unit.landing.merges import MOVED_TREE
from unit.landing.worlds import MOMENT, TIP

# origin's main after the checks: commit 924d6c075, which touches only the wake duties.
MOVED = "924d6c075" + "0" * 31
BASE_SAYS = "The one commit that moved touches only the wake duties."
CALL_SAYS = "The request is not green, so the merge is yours."
MERGE_SAYS = "The checks and the review cover the change."
COMMIT = "- 924d6c075 fix(board): the wake duties: only the board's timers moved"
# The merge agent's answer of criterion 1, with the commit that moved after its base line.
CALL = f"Verdict: call. {CALL_SAYS}\nBase: safe. {BASE_SAYS}\n{COMMIT}"
MERGE = f"Verdict: merge. {MERGE_SAYS}\nBase: safe. {BASE_SAYS}"
BRIEFED = MergeRead(tip=TIP, base=MOVED, base_tree=MOVED_TREE, at=MOMENT)
# The read of the call of criterion 1 as Lem 0.4.25 wrote it: the base sentence in `why`.
OLD_CALL = {
    "tip": TIP,
    "base": MOVED,
    "base_tree": MOVED_TREE,
    "verdict": "call",
    "base_call": "safe",
    "why": BASE_SAYS,
    "at": "2026-12-07T01:12:00Z",
}
