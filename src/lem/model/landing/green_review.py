"""The reasons of green that the review gives (`main:land.not_green`), each with its key: no
answer to the review now due, the must-fix of the newest answered review, and whether that
review covers the change as it is now.

A key says the cause, the same for a reader with the world and for one with none; what a reader
with no world cannot know gives no key there:

- `unreviewed`: no answer covers the round now due: none answered, or the last two attempts
  were silent. The record alone shows it.
- `must-fix`: the newest answered review left one; the review that left it (`identity`), since
  the key names the review, not each must-fix it keeps (`Reviewed.must`): the same review is the
  same must-fix, and a later one that leaves a must-fix leaves a new one. When the coverage's
  reason names it, its key goes with no words of its own. When the owner chose to merge with
  them filed at the stop after review rounds that keep leaving a must-fix, its words name his
  choice and each item (`stop_merged.words`), and its key stays the same.
- `uncovered`: the newest answered review does not cover the change now, one key for each
  cause: `stale` (nobody reviewed what changed after it) and `floor` (it is less than the change
  gets at the least), the first with the reason's words. With no world the coverage is unknown,
  and no key says it: a reader with no look takes the proposal's keys of it
  (`merge_approval_keys.stood_in`).
"""

from typing import TYPE_CHECKING

from lem.model.landing import front_stop, green_reason, review_due, stop_merged
from lem.model.landing.review import STALE, must_fix, newest, unmet
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.base import Moment
    from lem.records.landing.review import Reviewed
    from lem.records.record import Record

# The review attempts nobody answered after which the request goes on to the owner as not
# reviewed, and the rounds whose last one may leave a must-fix for him (`stages/land.md`,
# step 5).
SILENT_REVIEWS = 2
ROUNDS = 2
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
    if review_due.silent_run(landing, stop) >= SILENT_REVIEWS:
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
    """The must-fix the newest review left, the last of two rounds after the one mark of
    `review_due.since` (the gap round, the owner's newest repair at the stop, his repairs at
    the merge call, the front's stop) or not; with no words when the coverage's reason names
    it."""
    count = must_fix(last)
    if not count:
        return ()
    rounds = len(review_due.counted(landing, stop)) >= ROUNDS
    text = f"the review left {count} must-fix"
    if rounds:
        text = f"two rounds reviewed it: the last one left {count} must-fix"
    text = stop_merged.words(landing, last) or text
    words = None if worded else text
    facts = (count, rounds)
    return (green_reason.made("must-fix", words, identity(last), facts=facts),)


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
