"""The reviews in the checks of the proposal's details (`main:land.pr_text`,
`resolution_line`): each attempt with its kind, who answered and who did not (the short read of
a later run's output and the read of a resolution in their own words), what it found in the
change and what it saw outside it, and on the standard track why each profile ran or was left
out.

A round is named by its place across the task (`review_run.place`), never by
`Reviewed.attempt`, which counts the attempts that no source answered too, so that no two lines
name one round; such an attempt keeps its line with no round number. The round that read a
repair of the owner's at the merge call (`read_repair`) says so, with the commit it read and the
short line of his word (`OwnerWord.line`), and the merge agent's fix his Repair sent: his note
stays in the record for the repair's builder.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.app.landing import pr_his_repairs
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
# the short line of his word with the fix his Repair sent, and what it found.
REPAIRED = "Round {0} read the owner's repair at the merge (commit {1}; {2}): {3}."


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


def read_repair(review: Reviewed, landing: Landing) -> OwnerRepair | None:
    """The repair of the owner's at the merge call that a review read: the review is the first
    answered round of the change after his newest repair before it, one that did not end with
    no commit (`review_run.first_after`), and it read a tip other than the one he asked to
    repair; None otherwise."""
    if review.of != "change" or not review.answered:
        return None
    repair = repair_before(review, landing)
    if repair is None or repair.tip == review.tip:
        return None
    first = review_run.first_after(landing, repair.at)
    read = first is not None and first == review_run.place(landing, review)
    return repair if read else None


def repair_before(review: Reviewed, landing: Landing) -> OwnerRepair | None:
    """His newest repair at the merge call before `review` that did not end with no commit;
    None with none."""
    before = [one for one in landing.repairs if one.ended is None]
    found = [one for one in before if one.at < review.at]
    return found[-1] if found else None


def repaired_line(review: Reviewed, landing: Landing, fixed: str) -> str | None:
    """The sentence of the round that read a repair of the owner's at the merge call: its
    number, the commit it read, the short line of his word and what it found; None for any
    other review."""
    repair = read_repair(review, landing)
    if repair is None:
        return None
    place = review_run.place(landing, review)
    said = must_said(review, landing, fixed)
    return REPAIRED.format(place, review.tip[:SHORT], quoted(repair), said)


def quoted(repair: OwnerRepair) -> str:
    """The short line of the owner's word for the repair (its quote, channel and time, with
    none of his note or his message), then after a comma the merge agent's fix his Repair
    sent, on one line and in quotes, when it sent one."""
    said = repair.proof.line()
    if repair.fix is None:
        return said
    return f"{said}, the merge agent's fix '{pr_his_repairs.one_line(repair.fix)}'"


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
    place = review_run.place(landing, review)
    return "an attempt with no round number" if place is None else f"round {place}"


def lines(landing: Landing, fixed: str, *, full: bool) -> Lines:
    """Each review attempt, in its order."""
    return tuple(
        line
        for review in landing.reviews
        for line in review_line(review, landing, fixed, full=full)
    )
