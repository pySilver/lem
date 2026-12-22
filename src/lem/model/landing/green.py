"""Green: the seven conditions under which a pull request says green, in one function
(`stages/land.md` step 6), each unmet one a reason the pull request names
first (`main:land.not_green`).

The seven: the checks passed with the bar where it was, or lowered only where the review holds
the reason, and the review said of each test of the criteria that its failure on the base shows
the change's absence, and each test of the criteria that the base broke is still on its line;
a review with at least one source left no must-fix; no criterion changed during the build, but
by the owner's help on a breaker whose Yes or No is on record, and by a change and the change
back of his No; nothing of the owner's was decided without him by the dialectic, by experts
that did not settle it by `branch.one_lab` or by no level, and no criteria were approved
without him outside a permitted link correction; the checks were the main checkout's own;
no read of the criteria went unanswered
twice; a task on the fast track is not careful.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.model.asks import change_answer
from lem.model.landing import (
    bar,
    green_checks,
    green_owner,
    green_proof,
    green_reason,
    green_review,
    green_words,
    propose_criteria,
)
from lem.model.landing.propose_facts import small
from lem.records.decisions import CriterionChanged
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.model.decisions.experts import OneLab
    from lem.model.landing.world import World
    from lem.records.decisions import Taken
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
FAST = (
    "careful on the fast track ({0}): it took the fast track, with no interview, no "
    "personas' read of its criterion and no plan, so a person reads it"
)
# A change of a criterion as a reason: the criterion, what the change did to it, and why.
CHANGED = "criterion {0} {1} during the build: {2}"
# The end of a change's reason while the owner's Yes or No on it waits (`change_ask.py`).
WAITS = "; the owner has not confirmed it: his Yes or No on it waits"
# The end of a change's reason when every ask of his Yes or No on it was withdrawn, with no
# answer of his (`lem ask close`).
WITHDRAWN = "; the owner did not confirm it: its ask was withdrawn"
# What a change of the build did to its criterion, as a reason says it.
CHANGE_HOW = MappingProxyType(
    {"changed": "changed", "added": "was added", "removed": "was removed"}
)


def unread(record: Record) -> tuple[green_reason.Reason, ...]:
    """The reason of the personas' read: started twice in a row and nobody answered; one key
    for each source that did not answer, with its why, the first with the words, so that
    fewer silent sources than the owner approved keep his approval and a new one holds it."""
    reads = propose_criteria.done(record.task)
    if propose_criteria.quiet(reads) < SILENT_READS:
        return ()
    silent = reads[-1].silent
    text = unread_words(tuple((source.name, source.why) for source in silent))
    if not silent:
        return (green_reason.made("unread", text),)
    return tuple(
        green_reason.made(
            "unread",
            None if index else text,
            source.name,
            facts=(source.name, source.why),
        )
        for index, source in enumerate(silent)
    )


def unread_words(sources: tuple[tuple[str, str], ...]) -> str:
    """The words of the unread criteria, with each source that did not answer and why."""
    said = (f"; no answer from {name} ({why})" for name, why in sources)
    silent = "".join(said)
    started = "the personas' read was started twice and nobody answered"
    return f"the criteria were not read: {started}{silent}"


def changed_words(
    record: Record,
    change: CriterionChanged,
    who: Callable[[Taken], str] = green_words.taken_by,
) -> str:
    """The words of a change's reason: what it did and why, with the taker of its decision as
    `who` names it (the digest's words by default), and that his Yes or No on it waits when it
    does, or that its ask was withdrawn when it was."""
    why = green_words.change_why(record, change, who)
    text = CHANGED.format(change.criterion, CHANGE_HOW[change.how], why)
    if change_answer.waits(record.task, change):
        return f"{text}{WAITS}"
    if change_answer.unconfirmed(record.task, change):
        return f"{text}{WITHDRAWN}"
    return text


def counted(record: Record) -> tuple[CriterionChanged, ...]:
    """Each change of the build that keeps the request from green: no later approval of the
    owner's took it over, his help on a breaker did not make it or did with no Yes or No of his
    on record (`change_answer.unconfirmed`), and his No did not record it back (a change and its
    change back are no change). The board's overview of the criteria reads the same set."""
    changes = (
        one for one in record.task.decisions if isinstance(one, CriterionChanged)
    )
    backs = change_answer.backs_of(record.task)
    undone = set(backs) | {back.id for back in backs.values()}
    return tuple(
        change
        for change in changes
        if change.id not in undone
        and green_words.taken_over(record, change) is None
        and (
            change_answer.unconfirmed(record.task, change)
            or not green_words.owners_change(record, change)
        )
    )


def changed(record: Record) -> tuple[green_reason.Reason, ...]:
    """The reasons of the criteria: each change `counted` gives, what it did and why."""
    left = counted(record)
    return tuple(
        green_reason.made(
            "criterion-changed",
            changed_words(record, change),
            str(change.id),
            facts=(change.criterion, change.how, change.decision),
        )
        for change in left
    )


def fast(record: Record, careful: tuple[str, ...]) -> tuple[green_reason.Reason, ...]:
    """The reason of a careful task on the fast track: a person reads it."""
    if not careful or not small(record):
        return ()
    text = FAST.format(green_words.reason(careful[0]))
    return (green_reason.made("fast", text, facts=(careful[0],)),)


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
    made += green_checks.checks(landing) + bar.reasons(landing)
    made += green_review.review(record, world)
    made += green_checks.shown(record) + green_proof.reasons(record)
    made += green_checks.dropped(record)
    made += changed(record)
    lab = one_lab or green_owner.one_lab(landing.proposed)
    approval = green_owner.approval(task)
    if not careful and green_owner.proven_link(landing, world):
        approval = ()
    return made + approval + green_owner.decisions(task, lab)


def reasons(
    record: Record,
    careful: tuple[str, ...],
    world: World | None = None,
    one_lab: OneLab | None = None,
) -> tuple[str, ...]:
    """The words of every reason the pull request is not green (`found`)."""
    return green_reason.texts(found(record, careful, world, one_lab))
