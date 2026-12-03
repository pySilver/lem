"""The bar as the review judges it: each lowered bar that the newest answered review found in
the diff, with its verdict, as the reasons of green (`green.found`) and the pull request's lines
(`app/landing/pr_checks.py`) read it; and the form of one entry of the review's list
(`review_said.Said`, `bar`), with the pattern of one line of a review's record (`Line`), which
`review_said` reads from here.

No code finds a lowered bar. What lowers it (a comment that tells a checker to skip a line, a
test that no longer runs, a weaker assertion) is the reviewer's to find in the diff, in any
language (`prompts/review.md`, step 7). A lowered bar whose reason the review holds is the
reviewers' judgment and no reason for not green; one whose reason it does not hold is, with its
file, what it is and the review's sentence. With no answered review there is no list, and the
request is not green for that (`green_review.py`). The newest answered review gives the list, a
read of a conflict's resolution too, whose prompt asks it for the list of the whole change, as
it asks it for each test of the proof (`green_proof.py`); a read of a resolution comes only
after a review that left no must-fix (`review_due.resolution_due`), and a reason the review
does not hold is a must-fix (`review_form.bar_refused`).

A review says that it judged the bar (`Reviewed.bar_listed`). A review of Lem 0.4.16 does not:
its list held only the files its checks found, and an empty list there says nothing. While the
newest answered review is one of those, the bar is not judged, and the request is not green for
one reason of its own (`UNJUDGED`) until the next review. No code reads the marks those checks
kept (`Checked.lowered`).
"""

from typing import TYPE_CHECKING, Annotated

import msgspec

from lem.model.landing import green_reason, green_words
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.records.landing.record import Landing
    from lem.records.landing.review import Named, Reviewed

# A text of one line with a word in it: the one pattern of a line of a review's record.
type Line = Annotated[str, msgspec.Meta(pattern=r"^[^\n]*\S[^\n]*$")]
NO_REASON = "no reason given"
# The reason of a request whose newest answered review did not judge the bar.
UNJUDGED = (
    "no review of this release judged the bar: the next review lists each lowered bar"
)


class Found(Frozen, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """A lowered bar as the review's record writes it: its file (`name`), its line where it
    has one (a deleted or moved file has none), what it is, the reason the builder gave for it
    as the review found it (None for none), whether that reason holds, and why, in one
    sentence."""

    name: Line
    line: Annotated[int, msgspec.Meta(ge=1)] | None = None
    what: Line
    reason: Line | None = None
    holds: bool
    why: Line


def newest(landing: Landing) -> Reviewed | None:
    """The newest answered review; None before any."""
    answered = [one for one in landing.reviews if one.answered]
    return answered[-1] if answered else None


def listed(landing: Landing) -> tuple[Named, ...] | None:
    """Each lowered bar of the newest answered review's list; None with no answered review,
    and while that review did not judge the bar."""
    review = newest(landing)
    if review is None or not review.bar_listed:
        return None
    return review.lowered


def words(lowered: Named) -> str:
    """A lowered bar as a reason: the file and what it is, the builder's reason with one full
    stop after it, and the review's sentence."""
    builder = green_words.reason(lowered.reason or NO_REASON)
    where = f"`{lowered.name}` ({lowered.what})"
    return f"the bar is lower in {where}. The builder: {builder}. The review: {lowered.why}"


def reason(lowered: Named) -> green_reason.Reason:
    """A lowered bar as a reason, keyed by its file and what it is, so that the same bar keeps
    the owner's approval and a new one holds it."""
    facts = (lowered.name, lowered.what)
    return green_reason.made("lowered", words(lowered), lowered.name, facts=facts)


def reasons(landing: Landing) -> tuple[green_reason.Reason, ...]:
    """The reason of each lowered bar whose reason the newest answered review does not hold;
    or the one reason that it did not judge the bar."""
    review = newest(landing)
    if review is None:
        return ()
    if not review.bar_listed:
        return (green_reason.made("lowered", UNJUDGED),)
    return tuple(reason(one) for one in review.lowered if one.holds is not True)
