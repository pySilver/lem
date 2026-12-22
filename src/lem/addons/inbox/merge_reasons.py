"""The lines of a merge question after its first sentence (`body.merge_said`): the merge agent's
own reason for its call, each reason the pull request is not green, and, under a safe read on a
moved base, the move of the base in a line of its own, last, so that the owner never reads the
sentence about the base as the reason the merge is his.

The reason comes from the read the question asks about (`merges.review_of`); the base line from
the recorded read that counts (`merging.counted`), whose `why` is the sentence of the call on the
base, and never from the copy `merge_calls.calling` makes of a read that says merge, whose `why`
is Lem's rule. A read of Lem 0.4.25 on a moved base holds no reason of its verdict
(`merge_why.verdict_why`): its question names the review file that holds it, whose `Attached:` or
`Missing:` line stands above the question (`framed.named`).
"""

from typing import TYPE_CHECKING

from lem.model.landing import destination, green_shown, merge_texts, merge_why
from lem.model.owner import merging
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.owner.looks import Look
    from lem.records.landing.propose import MergeRead
    from lem.records.record import Record

IN_REVIEW = "Its reason is in the merge agent's review, `{0}`."
NO_REASON = "It gave no reason on its verdict line."
NOT_GREEN = "Not green:"
MOVED = "{0} moved after the checks to {1}; the merge agent reads the move as safe: {2}"
# The base whose name the landing did not record, which a proposed request always has.
BASE = "The base"
# A commit cut as the board cuts it (`board/views/activity/tell_merge.SHORT`).
SHORT = 9


def reason(read: MergeRead, reads: tuple[MergeRead, ...]) -> str:
    """The merge agent's reason for the call of `read`, one of the landing's `reads`, on one
    line; with none on record, the sentence that names the read's review file, else the one that
    says it gave none."""
    said = merge_why.verdict_why(read, reads)
    if said and said.strip():
        return flat(said)
    return NO_REASON if read.review is None else IN_REVIEW.format(read.review)


def after(look: Look) -> tuple[str, ...]:
    """The lines after the question's first sentence: the reasons it is not green, and the
    move of the base under a safe read, each part only when it has a line."""
    return tuple(filter(None, (not_green(look.record), moved(look))))


def not_green(record: Record) -> str | None:
    """The line "Not green:" and each reason, one to a line: the saved proposal's reasons, which
    hold the review's coverage, then each reason read again now that is not among them, such as
    a must-fix of a later review of the same tip, all as a person reads them
    (`green_shown.shown`). None when there is none."""
    proposed = (record.landing or Landing()).proposed
    saved = proposed.reasons if proposed else ()
    now = tuple(one for one in merge_texts.reasons_now(record) if one not in saved)
    found = green_shown.shown(record, (*saved, *now))
    if not found:
        return None
    lines = (f"- {flat(one)}" for one in found)
    return "\n".join((NOT_GREEN, *lines))


def moved(look: Look) -> str | None:
    """The line that says that the base moved after the checks, with the sentence of the merge
    agent's safe call on it, from the recorded read that counts; None with no such read."""
    read = merging.counted(look)
    if read is None or read.base_call != "safe":
        return None
    said = merge_why.base_why(read)
    if not said:
        return None
    base = destination.recorded(look.record.landing) or BASE
    return MOVED.format(base, read.base[:SHORT], flat(said))


def flat(text: str) -> str:
    """`text` on one line, its runs of spaces and line ends one space."""
    return " ".join(text.split())
