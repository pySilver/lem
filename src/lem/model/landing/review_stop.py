"""The hold of the stop after review rounds that keep leaving a must-fix
(`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, task 2), in the form of
`repair_limit.py`: a `Blocked` hold whose `why` names the round and the run, and whose `fix`
names the owner's three answers. The task's status stays as it is.

The hold is the stop's display for the board, `lem waiting` and the Inbox, and it refuses every
move of the task but a drop (`model/task/table.py`). The stop itself is `review_run.stop`'s: a
hold that something cleared does not take the task past the owner, since `phases` names the stop
from the rule, and `lem land stop` puts the hold back. `lem land read --record` puts it in the
same write as the round that makes the stop (`app/landing/review_changes.py`).

A hold of the stop's round is one whose `why` opens with "the review stopped the task at round
N," (`current`); a later write of the hold for that round keeps that opening.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.landing import other_hold, repair_limit, review_run
from lem.model.landing.world import Due
from lem.records.holds import Blocked
from lem.records.journal.task import StateNoted
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.record import Record
    from lem.records.task import Task

STOPPED = "the review stopped the task at round"


def hold_of(slug: str, found: review_run.Stop, now: Moment) -> Blocked:
    """The stop's hold for the task `slug`: why it stopped, and the owner's three answers."""
    run = len(found.counts)
    counts = ", ".join(map(str, found.counts))
    why = f"{STOPPED} {found.round}, after {run} rounds in a row with a must-fix: {counts}"
    fix = (
        f"the owner answers with lem land answer {slug} --round {found.round} "
        "repair|merge|drop: repair once more, merge with the findings filed as backlog "
        "items, or drop; the answer carries his word given after this stop, one whole "
        "sentence he typed in the session (--typed SENTENCE) or his reply in the Inbox "
        "(--reply ID)"
    )
    return Blocked(why=why, fix=fix, since=now)


def waiting(task: Task) -> Blocked | None:
    """The stop's hold on the task, of any round; None for another hold or none."""
    hold = task.hold
    if isinstance(hold, Blocked) and hold.why.startswith(f"{STOPPED} "):
        return hold
    return None


def current(task: Task, found: review_run.Stop) -> Blocked | None:
    """The stop's hold on the task when it is of the round the stop waits on."""
    hold = waiting(task)
    opening = f"{STOPPED} {found.round},"
    if hold is None or not hold.why.startswith(opening):
        return None
    return hold


def blocked(record: Record, now: Moment) -> Record:
    """The record with the stop's hold, when the rule stops the task and no other hold comes
    first (`other_hold.first`): in place of no hold, of the owner's wait for his read of the
    plan, or of a stop's hold of an older round; else the record as it is."""
    found = review_run.stop(record.landing or Landing())
    task = record.task
    if found is None or current(task, found) is not None:
        return record
    if other_hold.first(task, waiting(task)):
        return record
    hold = hold_of(task.slug, found, now)
    entry = StateNoted(at=now, status=task.status, hold="blocked", line=hold.why)
    return replace(
        record, task=replace(task, hold=hold), journal=(*record.journal, entry)
    )


def stopped(record: Record, *, out: bool = False) -> Due | None:
    """The stop's step, before the rows of a landing (after the repair limit, `ahead`, and on an
    open request after the forge's own answer, `phases.pending`), and of a task that a move
    took out of its landing (`out`, `phases.settled`): the wait for the owner while
    the stop's hold is on the task, the wait on another hold that comes first (`other_hold`),
    else `lem land stop`, which puts it back. While the rule does not stop the task, a new
    round when the owner answered the stop after the proposal of an open request with no hold,
    but never for a task out of its landing; else None."""
    landing = record.landing or Landing()
    found = review_run.stop(landing)
    task = record.task
    if found is None:
        return None if task.hold or out else review_run.answered_after_proposal(landing)
    hold = current(task, found)
    if hold is not None:
        return Due(step="wait", why=f"{hold.why}; {hold.fix}")
    why = hold_of(task.slug, found, task.since).why
    if other_hold.first(task, waiting(task)):
        return Due(step="wait", why=f"{why}, {other_hold.after(task)}")
    return Due(step="stop", why=f"{why}, and its hold is not on the task: it goes back")


def unanswered(record: Record, landing: Landing) -> Refusal | None:
    """The stop refuses a new landing or merge even if the task has no hold."""
    found = review_run.stop(landing)
    if found is None:
        return None
    task = record.task
    hold = hold_of(task.slug, found, task.since)
    return Refusal(
        "review-stop",
        f"{task.slug} waits for the owner: {hold.why}",
        f"lem land next {task.slug} names the way on",
    )


def refused(record: Record) -> Refusal | None:
    """Why `lem land stop` may not put the stop's hold on the task: the rule does not stop
    it, or another hold of the task comes first (`other_hold.first`)."""
    task, slug = record.task, record.task.slug
    if review_run.stop(record.landing or Landing()) is None:
        return Refusal(
            "no-stop",
            f"{slug} has no third review round in a row with a must-fix that waits for "
            "the owner's answer",
            f"lem land next {slug} names the landing's step",
        )
    if other_hold.first(task, waiting(task)):
        return Refusal(
            "held",
            f"{slug} holds another hold, which comes before the stop's",
            f"lem land next {slug} names the way on",
        )
    return None


def ahead(record: Record) -> Due | None:
    """The waits that the record alone names ahead of the rows of a landing that prepares:
    the repair limit of a red check (`repair_limit.due`), then the stop."""
    return repair_limit.due(record.task) or stopped(record)
