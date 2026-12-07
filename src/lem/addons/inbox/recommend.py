"""The `Recommended:` and `Why:` lines of a question card in the owner's Inbox (criterion 14 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`; `plannotator inbox --help`, "Decision
lines and picture choices"): each card whose record holds a recommendation names it, the label
exactly as one of its choices writes it, and no card names one that its record does not hold. A
breaker's comes from the part "The recommendation" of its document (`breaker_ask.py`); a merge's
is Merge when its merge agent's verdict is merge.
"""

from typing import TYPE_CHECKING

from lem.addons.inbox import merges

if TYPE_CHECKING:
    from lem.addons.inbox.source import RowFacts
    from lem.model.decisions.options import Recommended

MERGE = "merge"


def lines(said: Recommended | None) -> tuple[str, ...]:
    """The `Recommended:` line and the `Why:` line of `said`; none with no recommendation, and
    no `Why:` line with no reason."""
    if said is None:
        return ()
    why = (f"Why: {said.why}",) if said.why else ()
    return (f"Recommended: {said.label}", *why)


def merge(found: RowFacts) -> tuple[str, ...]:
    """The `Recommended:` line of a merge whose merge agent's verdict is merge; none for any
    other question, and for a merge whose merge agent calls the owner."""
    if found.row.kind != MERGE:
        return ()
    read = merges.review_of(found)
    if read is None or read.verdict != MERGE:
        return ()
    return ("Recommended: Merge",)
