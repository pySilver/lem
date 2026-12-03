"""The round of the merge agent's read, by the start of the agent it answers (`dispatches.py`),
and the passed run of the checks that answers a read that asked another round
(`mergeread.another_round`, `mergeread.latest`).

The round of an open task only grows (`start.round_of`), and a start of the merge agent keeps
the round of its brief, so a run of a later round than the read's came after the read whatever
the wall clock says: a round that rebases makes a new tip, which the read does not name, and a
round on a tip that holds origin's base runs the checks there and keeps the tip. A read of no
start on record, or a run that keeps no round (Lem 0.4.18 or before), goes by the base and the
time instead.
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lem.records.landing.propose import MergeDispatch, MergeRead
    from lem.records.landing.record import Landing


def dispatch_of(landing: Landing, read: MergeRead) -> MergeDispatch | None:
    """The start of the merge agent on record that `read` answers, or None for a read that
    names none, or one the landing does not keep."""
    if read.dispatch is None:
        return None
    found = (one for one in landing.dispatches if one.number == read.dispatch)
    return next(found, None)


def answered(landing: Landing, read: MergeRead) -> bool:
    """Whether a passed run of the read's tip came after the read: a run of a later round than
    the read's dispatch. A read with no dispatch on record, or a run with no round, goes by the
    base and the time: a run on the read's base, or one that began after the read."""
    checked = landing.checked
    if checked is None or checked.outcome != "passed" or checked.tip != read.tip:
        return False
    sent = dispatch_of(landing, read)
    if sent is None or checked.round is None:
        return checked.base == read.base or checked.at > read.at
    return checked.round > sent.round


def of_round(landing: Landing, read: MergeRead) -> bool:
    """Whether `read` counts in the landing's round now: its dispatch is of that round, or it
    names no dispatch on record."""
    sent = dispatch_of(landing, read)
    return sent is None or sent.round == landing.round
