"""The bar as the review judges it: each lowered bar that the newest answered review found in
the diff, with its verdict, as the reasons of green (`green.found`) and the pull request's lines
(`app/landing/pr_checks.py`) read it; and the form of one entry of the review's list
(`review_said.Said`, `bar`), with the pattern of one line of a review's record (`Line`), which
`review_said` reads from here.

No code finds a lowered bar. The code lists each line the change removes, by file, with no
pattern of paths, beside the review's brief (`review_brief.Inputs.removed`); which of those
lines are tests, and what else lowers the bar (a comment that tells a checker to skip a line, a
test that no longer runs, a weaker assertion), is the reviewer's to find, in any language, and
it judges each one (`prompts/review.md`, step 7). An entry whose `what` opens with `removed
test` is a test the change removes (`REMOVED_TEST`), which a file's line counts
(`docs/plans/2026-12-14-each-place-of-a-rule-listed.md`, rule D). A lowered bar whose reason
the review holds is the reviewers' judgment and no reason for not green; one whose reason it does
not hold is, with its file, what it is and the review's sentence. With no answered review there
is no list, and the request is not green for that (`green_review.py`). The newest answered
review gives the list, a read of a conflict's resolution too, whose prompt asks it for the list
of the whole change, as it asks it for each test of the proof (`green_proof.py`); a read of a
resolution comes only after a review that left no must-fix (`review_due.resolution_due`), and a
file with a reason the review does not hold is a must-fix (`review_form.bar_refused`).

The review lists one entry for each place it lowers the bar, one for each test the change
removes, each with its own verdict; Lem puts the entries of one file together (`grouped`), so
that the pull request names each file once, with the count of its entries and of its removed
tests, however many tests it lost (`docs/plans/2026-12-11-lowered-bars-listed-by-file.md`); the
body names the files that lost a test in a fold of its own (`app/landing/pr_removed_tests.py`).
A file holds only when the review holds the reason of each of its entries. The keys of green
stay one for each entry not held, as Lem 0.4.28 writes them, so that each approval of the owner
keeps its keys; the first key of a file carries the file's words, and the others none, so that
the head names the file once. A file of one entry keeps the words of that release.

A review says that it judged the bar (`Reviewed.bar_listed`). A review of Lem 0.4.17 does not:
its list held only the files its checks found, and an empty list there says nothing. While the
newest answered review is one of those, the bar is not judged, and the request is not green for
one reason of its own (`UNJUDGED`) until the next review. No code reads the marks those checks
kept (`Checked.lowered`).
"""

from typing import TYPE_CHECKING, Annotated

import msgspec

from lem.model.landing import green_reason, green_words
from lem.records.base import Frozen
from lem.records.landing.review import Named

if TYPE_CHECKING:
    from lem.records.landing.record import Landing
    from lem.records.landing.review import Reviewed

# A text of one line with a word in it: the one pattern of a line of a review's record.
type Line = Annotated[str, msgspec.Meta(pattern=r"^[^\n]*\S[^\n]*$")]
NO_REASON = "no reason given"
# The reason of a request whose newest answered review did not judge the bar.
UNJUDGED = (
    "no review of this release judged the bar: the next review lists each lowered bar"
)
# How the review's entry of a test the change removes opens its `what` (`prompts/review.md`,
# step 7).
REMOVED_TEST = "removed test"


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


class Group(Frozen, frozen=True, kw_only=True):
    """The lowered bars of one file: its path, and each entry the review lists for it, in the
    review's order."""

    name: str
    entries: tuple[Named, ...]

    @property
    def count(self) -> int:
        """How many lowered bars the file has."""
        return len(self.entries)

    @property
    def rejected(self) -> tuple[Named, ...]:
        """Each entry whose reason the review does not hold: one it judged false, and one it
        gave no verdict on."""
        return tuple(one for one in self.entries if one.holds is not True)

    @property
    def holds(self) -> bool:
        """Whether the review holds the reason of each entry of the file."""
        return not self.rejected

    @property
    def removed(self) -> tuple[Named, ...]:
        """Each entry of a test the change removes: its `what` opens with `removed test`."""
        return tuple(
            one for one in self.entries if (one.what or "").startswith(REMOVED_TEST)
        )

    @property
    def shown(self) -> Named:
        """The entry the file's line and reason show: its first not held, else its first
        removed test, else its first, so that a held skip never hides the removals' reason."""
        return (*self.rejected, *self.removed, *self.entries)[0]


def grouped(lowered: tuple[Named, ...]) -> tuple[Group, ...]:
    """The entries of `lowered` put together by file, each file where its first entry is."""
    files: dict[str, list[Named]] = {}
    for one in lowered:
        files.setdefault(one.name, []).append(one)
    return tuple(
        Group(name=name, entries=tuple(entries)) for name, entries in files.items()
    )


def counted(group: Group) -> str:
    """How many lowered bars a file has and, for more than one, how many of them are removed
    tests, when one is, and how many of their reasons the review does not hold ("not held"),
    or that it holds each ("all held")."""
    if group.count == 1:
        return "1 lowered bar"
    rejected = len(group.rejected)
    held = f"{rejected} not held" if rejected else "all held"
    return f"{group.count} lowered bars{removed_count(group)}, {held}"


def removed_count(group: Group) -> str:
    """How many of a file's lowered bars are removed tests, after a comma; empty for none."""
    removed = len(group.removed)
    if not removed:
        return ""
    return (
        ", 1 of them a removed test"
        if removed == 1
        else f", {removed} of them removed tests"
    )


def words(lowered: Named) -> str:
    """A lowered bar as a reason: the file and what it is, the builder's reason with one full
    stop after it, and the review's sentence. The words of a file of one entry."""
    where = f"`{lowered.name}` ({lowered.what})"
    return f"the bar is lower in {where}. {said(lowered)}"


def said(lowered: Named) -> str:
    """The builder's reason for a lowered bar, with one full stop after it, and the review's
    sentence on it."""
    builder = green_words.reason(lowered.reason or NO_REASON)
    return f"The builder: {builder}. The review: {lowered.why}"


def file_words(group: Group) -> str:
    """The reason of a file whose lowered bars the review does not all hold: the words of its
    one entry, or, for more than one, the file with its counts alone, since the body's line
    of the file carries the builder's reason and the review's sentence: so a body of 168 files
    with 1,667 lowered bars, none held, stays under GitHub's limit
    (`docs/plans/2026-12-11-lowered-bars-listed-by-file.md`, criterion 5)."""
    if group.count == 1:
        return words(group.entries[0])
    return f"the bar is lower in `{group.name}` ({counted(group)})"


def reason(lowered: Named, text: str | None) -> green_reason.Reason:
    """A lowered bar as a reason in the words `text`, keyed by its file and what it is, so
    that the same bar keeps the owner's approval and a new one holds it."""
    facts = (lowered.name, lowered.what)
    return green_reason.made("lowered", text, lowered.name, facts=facts)


def file_reasons(group: Group) -> tuple[green_reason.Reason, ...]:
    """The reason of each entry of a file that the review does not hold: the first carries
    the file's words, and the others none, so that the head names the file once."""
    rejected = group.rejected
    if not rejected:
        return ()
    first, *others = rejected
    head = reason(first, file_words(group))
    return (head, *(reason(one, None) for one in others))


def reasons(landing: Landing) -> tuple[green_reason.Reason, ...]:
    """The reason of each lowered bar whose reason the newest answered review does not hold,
    file by file; or the one reason that it did not judge the bar."""
    review = newest(landing)
    if review is None:
        return ()
    if not review.bar_listed:
        return (green_reason.made("lowered", UNJUDGED),)
    return tuple(
        found for group in grouped(review.lowered) for found in file_reasons(group)
    )
