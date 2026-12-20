"""The step of a landing that prepares as its record alone names it, for `lem land next SLUG
--record`, which reads no git (`app/landing/next_record.py`).

The step of a landing that prepares is the first row of `phases.PREPARING` whose evidence does
not hold, and each row reads the world gathered now; the board's rule gives no step there
(`model/owner/due.py`), and `taker.actor` gives it to the session, but in a round that the
server's run at the front of the merge line opened, where the board names this rule's row and
`taker.actor` gives it to the server until a stop line of the run (`front_round.py`). This rule
reads the same rows in their order from what the record keeps of this round: the waits that the
record names ahead of them (a hold of a refusal that only the owner clears, the repair limit, the
review's stop), then
`start`, `base`, `checks`, the review (`read`), the filing (`file`) and the proposal. A step that
only the world shows (a worktree with changes, a setup that waits, the explainer page) is no row
here: `lem land next SLUG` reads the world and names it, and the answer says that this step is the
record's.
"""

from typing import TYPE_CHECKING

from lem.model.landing import (
    carry,
    filing,
    review,
    review_cover,
    review_stop,
    waits_for,
)
from lem.model.landing.world import Due
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.records.record import Record

UNSTARTED = Due(step="start", why="this round of the landing has not started")
UNBASED = Due(step="base", why="no rebase of this round is on record")
UNCHECKED = Due(
    step="checks", why="no run of the checks is on record since this round's rebase"
)
UNREAD = Due(step="read", why="no answered review on record covers the checked tip")
UNFILED = Due(step="file", why="a finding of the review on record waits for its place")
PROPOSE = Due(
    step="propose", why="the review on record is answered: the proposal is due"
)


def preparing(record: Record) -> Due:
    """The step of the task's landing that prepares, as its record names it."""
    ahead = waits_for.due(record) or review_stop.ahead(record)
    if ahead is not None:
        return ahead
    landing = record.landing or Landing()
    return started(record, landing) or checked(landing) or reviewed(record, landing)


def started(record: Record, landing: Landing) -> Due | None:
    """`start` while this round has not started, `base` while it has no rebase on record since
    its start; None once both are on record."""
    begun = landing.started
    if record.task.status != "landing" or begun is None:
        return UNSTARTED
    if begun.round != landing.round:
        return UNSTARTED
    based = landing.based
    return UNBASED if based is None or based.at < begun.at else None


def checked(landing: Landing) -> Due | None:
    """`checks` while no run on record follows the rebase, or the last one did not pass; None
    once a passed run follows it."""
    run, based = landing.checked, landing.based
    if run is None or (based is not None and run.at < based.at):
        return UNCHECKED
    if run.outcome != "passed":
        why = f"the last run of the checks on record is {run.outcome}"
        return Due(step="checks", why=why)
    return None


def reviewed(record: Record, landing: Landing) -> Due:
    """A clean rebase carries the review of the change. A later test run can still need
    a read of its own before the findings are filed or the change is proposed."""
    change, run, based = carry.newest(landing), landing.checked, landing.based
    if change is None or run is None:
        return UNREAD
    if change.at < run.at and not (based and based.carried):
        return UNREAD
    due = later(record, landing, run.tip)
    if due is not None:
        return due
    return UNFILED if filing.waiting(landing) else PROPOSE


def later(record: Record, landing: Landing, tip: str) -> Due | None:
    """A later pass may need a short read. If output returns to what a review covered
    after a silent attempt, the ordinary review limit applies instead."""
    last = review.answered(landing)
    if last is not None and review.unread_run(record, tip, last) is not None:
        if review_cover.later_held(landing) is None:
            return Due(step="read", why=review.LATER_RUN)
    elif review.newest(landing) is None:
        remaining = review.remaining(record, landing, (UNREAD.why,))
        if isinstance(remaining, Due):
            return remaining
    return None
