"""Whether an open pull request's green waits for the short read of changed output on its own
commits, so that nothing shows it green meanwhile: the line Lem writes into its text, the
board's panel and the wait of its merge.

The landing asks the one rule of when the read is due, with the world (`owed`:
`review.renewal`, by changed output, `review.changed`). The board reads no git, and so no
world: it asks the record alone (`seen`, and `shows_green` for a view that says green or not
green), as `record_step.py` reads the rows of `phases`. A green
proposal stands in for a review that left its tip nothing else open, and the review the
proposal stood on for the one the read binds. A clean rebase, whose run is on another tip, and a
failed run are no part of it.
"""

from typing import TYPE_CHECKING

from lem.model.landing import green_proof, review, review_cover
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.landing.propose import Proposed
    from lem.records.landing.review import Reviewed
    from lem.records.record import Record

# The reason that takes the place of the green, on the board and in the pull request's text.
REASON = "one read of new test output is due"


def owed(record: Record, world: World) -> bool:
    """Whether the green proposal of the tip of `world` owes the short read of what a run on
    that tip printed: `review.renewal` is due, by changed output (`review.changed`)."""
    proposed = green_of(record)
    if proposed is None or proposed.tip != world.tip:
        return False
    return review.changed(record, world) is not None and review.renewal(record, world)


def seen(record: Record) -> bool:
    """Whether the record alone shows the read owed: the run on record is on the tip of the
    green proposal, and no verdict of the newest answered review at or before that proposal
    binds what a test of it printed (`green_proof.unbound`), until two silent reads."""
    proposed, red = green_of(record), record.task.criteria.red
    if proposed is None or red is None or red.inputs.tip != proposed.tip:
        return False
    landing = record.landing or Landing()
    stood = stood_on(landing, proposed)
    if stood is None or review_cover.later_held(landing):
        return False
    return green_proof.unbound(red, stood)


def shows_green(record: Record) -> bool:
    """Whether the board shows the proposal on record green: it said green, and its own
    commits owe no read (`seen`)."""
    return green_of(record) is not None and not seen(record)


def stood_on(landing: Landing, proposed: Proposed) -> Reviewed | None:
    """The newest answered review at or before the proposal `proposed`: the review its green
    stood on, also after a short read that a round made since; None with none."""
    answered = (one for one in landing.reviews if one.answered)
    stood = [one for one in answered if one.at <= proposed.at]
    return stood[-1] if stood else None


def green_of(record: Record) -> Proposed | None:
    """The proposal on record, when it said green; None otherwise."""
    proposed = record.landing.proposed if record.landing else None
    return proposed if proposed is not None and proposed.green else None
