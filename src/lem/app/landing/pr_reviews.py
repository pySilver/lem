"""The reviews in the checks of the proposal's details (`main:land.pr_text`,
`resolution_line`): each attempt with its kind, who answered and who did not (the short read of
a later run's output and the read of a resolution in their own words), what it found in the
change and what it saw outside it, and on the standard track why each profile ran or was left
out.

A round is named by its place across the task (`review_run.numbered`), never by
`Reviewed.attempt`, which counts the attempts that no source answered too, so that no two lines
name one round; such an attempt keeps its line with no round number. The round that read a
repair of the owner's at the merge call (`read_repair`) says so, with the commit it read and his
words (`docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md`, criterion 6)."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.app.landing.pr_words import words
from lem.model.landing import review_run
from lem.model.landing.propose_runs import SHORT

if TYPE_CHECKING:
    from lem.app.landing.pr_inputs import Lines
    from lem.records.landing.record import Landing
    from lem.records.landing.repair import OwnerRepair
    from lem.records.landing.review import Counts, Reviewed

KIND_SAYS = MappingProxyType(
    {
        "read": "one read",
        "round": "a review round with the profiles that fit",
        "full": "the project's full set",
    }
)
QUIET = "; no answer from {0.name} ({0.why})"
RAN = "  - ran {0.name}: {0.why}"
LEFT = "  - left out {0.name}: {0.why}"
# The round that read a repair of the owner's at the merge call: its number, the commit it read,
# his words and what it found.
REPAIRED = "Round {0} read the owner's repair at the merge (commit {1}){2}: {3}."


def found(review: Reviewed) -> str:
    """What a review found in the change: its call and the count of each level."""
    if not review.answered:
        return "not reviewed"
    counts = review.counts
    call = "must-fix" if counts.must_fix else "clean"
    return f"{call}, {counted(counts)}"


def counted(counts: Counts) -> str:
    """Each level with its count."""
    return f"{counts.must_fix} must-fix, {counts.should} should, {counts.nit} nit"


def who(review: Reviewed, *, full: bool) -> str:
    """Who answered, and on the standard track who did not and why."""
    names = ", ".join(review.answered)
    said = f"answered: {names}" if review.answered else "no source answered"
    if not full:
        return said
    return said + "".join(map(QUIET.format, review.silent))


def profiles(review: Reviewed) -> Lines:
    """Why each profile of a round ran or was left out."""
    ran = tuple(map(RAN.format, review.ran))
    return ran + tuple(map(LEFT.format, review.left_out))


def number(review: Reviewed, landing: Landing) -> int | None:
    """The place of a review among the task's rounds (`review_run.rounds`), from 1; None for
    an attempt that no source answered, which is no round."""
    found = review_run.rounds(landing)
    return next(
        (place for place, one in enumerate(found, start=1) if one is review), None
    )


def read_repair(review: Reviewed, landing: Landing) -> OwnerRepair | None:
    """The repair of the owner's at the merge call that a review read: the review is the first
    answered round of the change after his newest repair before it, one that did not end with
    no commit, and it read a tip other than the one he asked to repair; None otherwise."""
    if review.of != "change" or not review.answered:
        return None
    before = [
        one for one in landing.repairs if one.ended is None and one.at < review.at
    ]
    if not before or before[-1].tip == review.tip:
        return None
    repair = before[-1]
    after = (one for one in review_run.rounds(landing) if one.at > repair.at)
    return repair if next(after, None) is review else None


def repaired_line(review: Reviewed, landing: Landing, fixed: str) -> str | None:
    """The sentence of the round that read a repair of the owner's at the merge call: its
    number, the commit it read, his words on one line and what it found; None for any other
    review."""
    repair = read_repair(review, landing)
    if repair is None:
        return None
    place, tip = number(review, landing), review.tip[:SHORT]
    return REPAIRED.format(
        place, tip, quoted(repair), must_said(review, landing, fixed)
    )


def quoted(repair: OwnerRepair) -> str:
    """His words of what to repair, on one line and in quotes after a comma; nothing when the
    repair has none."""
    his = " ".join((repair.what or "").split())
    return f", '{his}'" if his else ""


def must_said(review: Reviewed, landing: Landing, fixed: str) -> str:
    """What a round found: no must-fix or their count, then what it saw outside the change."""
    must = review.counts.must_fix
    said = f"{must} must-fix" if must else "no must-fix"
    return said + words(review, landing, fixed)


def newest_repair_line(landing: Landing, fixed: str) -> str | None:
    """The sentence of the round that read the owner's newest repair at the merge call, among
    the reviews of this landing; None while no round read it, or with no repair."""
    if not landing.repairs:
        return None
    newest = landing.repairs[-1]
    for review in landing.reviews:
        if read_repair(review, landing) == newest:
            return repaired_line(review, landing, fixed)
    return None


def review_line(review: Reviewed, landing: Landing, fixed: str, *, full: bool) -> Lines:
    """One review attempt, the short read of a later run's output, or the read of a
    conflict's resolution."""
    kind, answered = KIND_SAYS[review.kind], who(review, full=full)
    if review.later_run is not None:
        said = found(review)
        line = (
            "- the read of what a later run of the tests printed on the branch "
            f"({kind}; {answered}): {said}"
        )
        return (line,)
    if review.of == "resolution":
        said = found(review)
        return (
            f"- the read of the conflict's resolution ({kind}; {answered}): {said}",
        )
    repaired = repaired_line(review, landing, fixed)
    if repaired is None:
        said = found(review) + words(review, landing, fixed)
        line = f"- the review, {named(review, landing)} ({kind}; {answered}): {said}"
    else:
        line = f"- {repaired}"
    return (line, *profiles(review)) if full else (line,)


def named(review: Reviewed, landing: Landing) -> str:
    """How a review's line names it: its round across the task, or an attempt with no round
    number when no source answered it."""
    place = number(review, landing)
    return "an attempt with no round number" if place is None else f"round {place}"


def lines(landing: Landing, fixed: str, *, full: bool) -> Lines:
    """Each review attempt, in its order."""
    return tuple(
        line
        for review in landing.reviews
        for line in review_line(review, landing, fixed, full=full)
    )
