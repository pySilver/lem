"""The bar as the review judges it: each lowered bar that the newest answered review found in
the diff, with its verdict, as the reasons of green (`green.found`) and the pull request's lines
(`app/landing/pr_checks.py`) read it; and the form of one entry of the review's list
(`review_said.Said`, `bar`), whose absence from an answered record `review_form.bar_refused`
refuses.

No code finds a lowered bar. What lowers it (a comment that tells a checker to skip a line, a
test that no longer runs, a weaker assertion) is the reviewer's to find in the diff, in any
language (`prompts/review.md`, step 7). A lowered bar whose reason the review holds is the
reviewers' judgment and no reason for not green; one whose reason it does not hold is, with its
file, what it is and the review's sentence. With no answered review there is no list, and the
request is not green for that (`green_review.py`). The newest answered review gives the list, a
read of a conflict's resolution too, whose prompt asks it for the list of the whole change, as
it asks it for each test of the proof (`green_proof.py`).

A review of Lem 0.4.16 listed only the files that its checks found, with no `what`: each such
entry takes what those checks kept of its file (`Checked.lowered`), so that its reason and its
key read as before. The release after this one may drop that read.
"""

from typing import TYPE_CHECKING, Annotated

import msgspec

from lem.model.landing import green_reason, green_words
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.records.landing.checks import Lowered
    from lem.records.landing.record import Landing
    from lem.records.landing.review import Named

# A text of one line with a word in it, as `review_said.Line` reads it.
type Line = Annotated[str, msgspec.Meta(pattern=r"^[^\n]*\S[^\n]*$")]
NO_REASON = "no reason given"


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


class LoweredBar(Frozen, frozen=True, kw_only=True):
    """One lowered bar as the review judged it: its file, its line, what it is (None for a
    word of Lem 0.4.16 whose checks kept nothing of the file), the reason the builder gave,
    whether the review holds it (None for no verdict), and the review's sentence."""

    path: str
    line: int | None = None
    what: str | None = None
    reason: str | None = None
    holds: bool | None = None
    said: str


def judged(named: Named, kept: tuple[Lowered, ...]) -> tuple[LoweredBar, ...]:
    """One entry of the review's list as lowered bars: itself, or for a word of Lem 0.4.16,
    which names its file alone, each mark the checks of that release kept of the file."""
    if named.what is not None:
        found = LoweredBar(
            path=named.name,
            line=named.line,
            what=named.what,
            reason=named.reason,
            holds=named.holds,
            said=named.why,
        )
        return (found,)
    marks = tuple(
        LoweredBar(path=named.name, what=one.how, reason=one.reason, said=named.why)
        for one in kept
        if one.path == named.name
    )
    alone = (LoweredBar(path=named.name, said=named.why),)
    return tuple(
        msgspec.structs.replace(one, holds=named.holds) for one in marks or alone
    )


def listed(landing: Landing) -> tuple[LoweredBar, ...] | None:
    """Each lowered bar of the newest answered review's list; None with no answered review."""
    answered = [one for one in landing.reviews if one.answered]
    if not answered:
        return None
    kept = landing.checked.lowered if landing.checked else ()
    newest = answered[-1].lowered
    return tuple(one for named in newest for one in judged(named, kept))


def words(lowered: LoweredBar) -> str:
    """A lowered bar as a reason: the file and what it is, the builder's reason with one full
    stop after it, and the review's sentence."""
    what = f" ({lowered.what})" if lowered.what else ""
    builder = green_words.reason(lowered.reason or NO_REASON)
    where = f"`{lowered.path}`{what}"
    return f"the bar is lower in {where}. The builder: {builder}. The review: {lowered.said}"


def reason(lowered: LoweredBar) -> green_reason.Reason:
    """A lowered bar as a reason, keyed by its file and what it is, so that the same bar keeps
    the owner's approval and a new one holds it."""
    facts = (lowered.path, lowered.what)
    return green_reason.made("lowered", words(lowered), lowered.path, facts=facts)


def reasons(landing: Landing) -> tuple[green_reason.Reason, ...]:
    """The reason of each lowered bar whose reason the newest answered review does not
    hold."""
    found = listed(landing) or ()
    return tuple(reason(one) for one in found if one.holds is not True)
