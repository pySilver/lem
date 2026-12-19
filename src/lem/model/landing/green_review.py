"""The reasons of green that the review gives (`main:land.not_green`), each cause with its own
key. The record shows `unreviewed` when no answer covers the round or the last two attempts were
silent. `must-fix` names the review that left it. Its words may sit under coverage or name the
items the owner chose to file (`stop_merged.words`), but its key stays.

`uncovered` keeps `stale` for a change after the review and `floor` for too little review, with
the words on the first. With no world the coverage keys come from the proposal
(`merge_approval_keys.stood_in`), since the record alone cannot judge them.
"""

from typing import TYPE_CHECKING

from lem.model.landing import (
    front_stop,
    green_reason,
    review_due,
    scope_end,
    stop_merged,
)
from lem.model.landing.review import STALE, must_fix, newest, unmet
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.base import Moment
    from lem.records.landing.review import Reviewed
    from lem.records.record import Record

SILENT = "not reviewed: the review was started twice and no source answered"
UNREVIEWED = "unreviewed"
UNCOVERED = "uncovered"
NOT_COVERED = "the review does not cover this change: {0}"
# A cause the review does not cover the change, and the lines of the floor it missed.
type Cause = tuple[str, tuple[str, ...]]


def review(record: Record, world: World | None) -> tuple[green_reason.Reason, ...]:
    """The reasons of the review: none answered, two attempts after the newest answered one
    nobody answered since the mark of `review_due.since` (`main:land.due_of`), or the must-fix
    and the coverage of the newest."""
    landing = record.landing or Landing()
    last = newest(landing)
    stop = front_stop.since(record)
    if review_due.silent_run(landing, stop) >= review_due.SILENT_REVIEWS:
        return (green_reason.made(UNREVIEWED, SILENT, facts=("silent",)),)
    if last is None:
        return (
            green_reason.made(UNREVIEWED, "no review read the change", facts=("none",)),
        )
    coverage = uncovered(record, last, world)
    worded = any(reason.text for reason in coverage)
    return fixes(landing, last, worded=worded, stop=stop) + coverage


def fixes(
    landing: Landing, last: Reviewed, *, worded: bool, stop: Moment | None = None
) -> tuple[green_reason.Reason, ...]:
    """The must-fix the newest review left, with why the rounds are used when they are
    (`review_due.used`, after the one mark of `review_due.since`: the gap round, the owner's
    newest repair at the stop, his repairs at the merge call, the front's stop); with no
    words when the coverage's reason names it."""
    count = must_fix(last)
    if not count:
        return ()
    used = review_due.used(landing, stop)
    text = f"the review left {count} must-fix"
    if used is not None:
        text = f"{used}: the last one left {count} must-fix"
    text = stop_merged.words(landing, last) or text
    words = None if worded else text
    facts = fix_facts(landing, last, stop)
    return (green_reason.made("must-fix", words, identity(last), facts=facts),)


def fix_facts(
    landing: Landing, last: Reviewed, stop: Moment | None
) -> tuple[object, ...]:
    """Keep the count and round flag of an earlier approval even when another round is
    now due. A fix that needs a change of scope gives a new reason of its own."""
    end = scope_end.of(landing, last)
    if end is not None:
        return must_fix(last), end.round, end.why
    rounds = review_due.counted(landing, stop)
    return must_fix(last), len(rounds) >= review_due.ROUNDS


def identity(review: Reviewed) -> str:
    """Which review it is on the record: the tip it read, its attempt and its moment. A
    must-fix belongs to the review that left it, so the same newest review is the same
    must-fix, and a later review that leaves one leaves a new one."""
    moment = review.at.isoformat()
    return f"{review.tip} {review.attempt} {moment}"


def uncovered(
    record: Record, last: Reviewed, world: World | None
) -> tuple[green_reason.Reason, ...]:
    """The coverage and scope requirements that the newest review did not meet, one key for
    each cause; with no world, none: the coverage is unknown there."""
    if world is None:
        return ()
    left = unmet(record, last, world)
    fixed = f"the last one left {must_fix(last)} must-fix"
    floors = tuple(one for one in left if one not in {STALE, fixed})
    causes = (("stale", ()),) * (STALE in left)
    causes += (("floor", floors),) * bool(floors)
    return keyed(causes, NOT_COVERED.format(", and ".join(left)))


def keyed(causes: tuple[Cause, ...], text: str) -> tuple[green_reason.Reason, ...]:
    """The reason of the coverage: one key for each cause, with the lines of the floor it
    missed as its facts, the first with the words."""
    return tuple(
        green_reason.made(UNCOVERED, None if index else text, cause, facts=facts)
        for index, (cause, facts) in enumerate(causes)
    )
