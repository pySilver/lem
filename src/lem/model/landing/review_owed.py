"""What the review of a green proposal covered, from the record alone.

A failed run cuts off earlier verdicts even when a later pass prints the same output.
Two unanswered attempts end the wait for a read, but cannot restore green. Until the
next proposal the board uses the answer the current proposal saw.
"""

from typing import TYPE_CHECKING

from lem.model.landing import review, review_cover
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.landing.propose import Proposed
    from lem.records.record import Record

REASON = "the review does not cover the latest test run"
STOPPED = "two review attempts got no answer. Check the merge review before you merge."


def owed(record: Record, world: World) -> bool:
    """Whether the landing must remove green from the text of this tip's pull request."""
    proposed = green_of(record)
    if proposed is None or proposed.tip != world.tip:
        return False
    return review.later_run(record, world) is not None


def seen(record: Record) -> bool:
    """Whether the proposal's own test run has lost the proof its green stood on."""
    proposed = green_of(record)
    if proposed is None:
        return False
    last = review.answered(record.landing or Landing(), proposed)
    return (
        last is not None and review.unread_run(record, proposed.tip, last) is not None
    )


def reason(record: Record) -> str:
    """What to do when a later run lacks a verdict, even after the last attempt."""
    if review_cover.later_held(record.landing or Landing()):
        return STOPPED
    if not review.renewal(record):
        return "wait for Lem to update the pull request with the review"
    return f"{REASON}. Wait for Lem to review it."


def shows_green(record: Record) -> bool:
    """Whether the board shows the proposal on record green: it said green, and its own
    commits owe no read (`seen`)."""
    return green_of(record) is not None and not seen(record)


def green_of(record: Record) -> Proposed | None:
    """The proposal on record, when it said green; None otherwise."""
    proposed = record.landing.proposed if record.landing else None
    return proposed if proposed is not None and proposed.green else None
