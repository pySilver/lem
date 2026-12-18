"""The `Recommended:` and `Why:` lines of a question card in the owner's Inbox: each card whose
record holds a recommendation names it, the label exactly as one of its choices writes it, and
no card names one that its record does not hold. A breaker's comes from the part "The
recommendation" of its document (`breaker_ask.py`); a merge's is Merge when its merge agent's
verdict is merge, and Repair with the agent's reason when its call offers a fix and recommends
it (`MergeRead.offer`).
"""

from typing import TYPE_CHECKING

from lem.addons.inbox import merges
from lem.model.decisions.options import Recommended

if TYPE_CHECKING:
    from lem.addons.inbox.source import RowFacts

MERGE = "merge"


def lines(said: Recommended | None) -> tuple[str, ...]:
    """The `Recommended:` line and the `Why:` line of `said`; none with no recommendation, and
    no `Why:` line with no reason."""
    if said is None:
        return ()
    why = (f"Why: {said.why}",) if said.why else ()
    return (f"Recommended: {said.label}", *why)


def merge(found: RowFacts) -> tuple[str, ...]:
    """The `Recommended: Merge` line of a merge whose merge agent's verdict is merge, or the
    `Recommended: Repair` and `Why:` lines of a call whose offer recommends its fix; none for
    any other question."""
    if found.row.kind != MERGE:
        return ()
    read = merges.review_of(found)
    if read is None:
        return ()
    if read.verdict == MERGE:
        return ("Recommended: Merge",)
    offer = read.offer
    if offer is None or offer.recommended is None:
        return ()
    return lines(Recommended(label=offer.recommended, why=offer.why or ""))
