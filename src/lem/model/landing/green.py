"""Green: the seven conditions under which a pull request says green, in one function
(`landing.md` H 5; `stages/land.md` step 6), each unmet one a reason the pull request names
first (`main:land.not_green`).

The seven: the checks passed with the bar where it was, or lowered only where the review holds
the reason; a review with at least one source left no must-fix; no criterion changed during the
build; nothing of the owner's was decided without him by the dialectic, by experts that did not
settle it by `branch.one_lab` or by no level, and no criteria were approved without him; the
checks were the main checkout's own; no read of the criteria went unanswered twice; a task on
the fast track is not careful.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.model.landing import (
    green_checks,
    green_owner,
    green_reason,
    green_words,
    propose_criteria,
    review_due,
)
from lem.model.landing.propose_facts import small
from lem.model.landing.review import must_fix, newest, unmet
from lem.records.decisions import CriterionChanged
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.decisions.experts import OneLab
    from lem.model.landing.world import World
    from lem.records.landing.review import Reviewed
    from lem.records.record import Record

# What green means, in one sentence that the pull request's first line and the board's copies
# share: true of every green request, also one whose criterion changed and the owner approved
# the change.
MEANS = (
    "The checks passed with the bar where it was or lowered with a reason the review holds, "
    "the review left no must-fix, no criterion changed without the owner's approval, and each "
    "decision past the personas was settled by experts of two model families, or of one lab "
    "where the settings allow it"
)
# The personas' reads of the criteria in a row that nobody answered after which the request
# is proposed as not green (`stages/interview.md`, step 5).
SILENT_READS = 2
# The review attempts nobody answered after which the request goes on to the owner as not
# reviewed, and the rounds whose last one may leave a must-fix for him (`stages/land.md`,
# step 5).
SILENT_REVIEWS = 2
ROUNDS = 2
SILENT = "not reviewed: the review was started twice and no source answered"
FAST = (
    "careful on the fast track ({0}): it took the fast track, with no interview, no "
    "personas' read of its criterion and no plan, so a person reads it"
)
# A change of a criterion as a reason: the criterion, what the change did to it, and why.
CHANGED = "criterion {0} {1} during the build: {2}"
# What a change of the build did to its criterion, as a reason says it.
CHANGE_HOW = MappingProxyType(
    {"changed": "changed", "added": "was added", "removed": "was removed"}
)


def unread(record: Record) -> tuple[green_reason.Reason, ...]:
    """The reason of the personas' read: started twice in a row and nobody answered."""
    reads = propose_criteria.done(record.task)
    if propose_criteria.quiet(reads) < SILENT_READS:
        return ()
    silent = "".join(
        f"; no answer from {source.name} ({source.why})" for source in reads[-1].silent
    )
    started = "the personas' read was started twice and nobody answered"
    return (
        green_reason.made("unread", f"the criteria were not read: {started}{silent}"),
    )


def review(record: Record, world: World | None) -> tuple[green_reason.Reason, ...]:
    """The reason of the review: none answered, two attempts after the newest answered one
    nobody answered (`main:land.due_of`), or the newest left a must-fix, the last of two
    rounds after the gap round (`review_due.counted`) or not. A must-fix is unproven: the
    review keeps a count of them only."""
    landing = record.landing or Landing()
    last = newest(landing)
    if review_due.silent_run(landing) >= SILENT_REVIEWS:
        return (green_reason.made("silent-review", SILENT),)
    if last is None:
        return (green_reason.made("no-review", "no review read the change"),)
    coverage = uncovered(record, last, world)
    if coverage:
        return coverage
    count = must_fix(last)
    if not count:
        return ()
    left = f"the review left {count} must-fix"
    if len(review_due.counted(landing)) >= ROUNDS:
        left = f"two rounds reviewed it: the last one left {count} must-fix"
    return (green_reason.made("must-fix", left, unproven=True),)


def uncovered(
    record: Record, last: Reviewed, world: World | None
) -> tuple[green_reason.Reason, ...]:
    """The coverage and scope requirements that the latest review did not meet; unproven when
    one of them is a must-fix, which the review keeps as a count only."""
    if world is None:
        return ()
    left = unmet(record, last, world)
    if not left or (len(left) == 1 and must_fix(last)):
        return ()
    joined = ", and ".join(left)
    text = f"the review does not cover this change: {joined}"
    return (green_reason.made("uncovered", text, unproven=bool(must_fix(last))),)


def changed(record: Record) -> tuple[green_reason.Reason, ...]:
    """The reasons of the criteria: each change of the build that no later approval of the
    owner's took over and that his help on a breaker did not make, what it did and why."""
    left = (
        change
        for change in record.task.decisions
        if isinstance(change, CriterionChanged)
        and green_words.taken_over(record, change) is None
        and not green_words.owners_change(record, change)
    )
    return tuple(
        green_reason.made(
            "criterion-changed",
            CHANGED.format(
                change.criterion,
                CHANGE_HOW[change.how],
                green_words.change_why(record, change),
            ),
            str(change.id),
        )
        for change in left
    )


def fast(record: Record, careful: tuple[str, ...]) -> tuple[green_reason.Reason, ...]:
    """The reason of a careful task on the fast track: a person reads it."""
    if not careful or not small(record):
        return ()
    text = FAST.format(green_words.reason(careful[0]))
    return (green_reason.made("fast", text),)


def found(
    record: Record,
    careful: tuple[str, ...],
    world: World | None = None,
    one_lab: OneLab | None = None,
) -> tuple[green_reason.Reason, ...]:
    """Every reason the pull request is not green, with its key, in the order the owner reads
    them; none means green. `careful` is each reason the request is careful
    (`propose_careful.why`). `one_lab` is the `branch.one_lab` a new proposal takes; a read
    again of the proposal on record leaves it out and takes the proposal's
    (`green_owner.one_lab`)."""
    landing = record.landing or Landing()
    task = record.task
    made = fast(record, careful) + unread(record)
    made += green_checks.checks(landing) + review(record, world)
    made += green_checks.shown(record) + changed(record)
    lab = one_lab or green_owner.one_lab(landing.proposed)
    return made + green_owner.approval(task) + green_owner.decisions(task, lab)


def reasons(
    record: Record,
    careful: tuple[str, ...],
    world: World | None = None,
    one_lab: OneLab | None = None,
) -> tuple[str, ...]:
    """The words of every reason the pull request is not green (`found`)."""
    return green_reason.texts(found(record, careful, world, one_lab))
