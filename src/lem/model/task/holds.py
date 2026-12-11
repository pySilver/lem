"""The holds a task's own commands set and clear: the owner's wait, the resume of a park, and
what a move or a drop leaves of a hold (the design's part 3, "The task: a status and a hold").

No command of this release parks a task: a park is a hold that a release before wrote, and the
resume gives back the hold that park put aside. A move clears the owner's wait, a breaker and a
block, which the move answers; a drop keeps only the release stop, which the resume of a dropped
task reads.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.task import breaker_question, owner_question
from lem.records.criteria import Waited
from lem.records.holds import BreakerHold, OwnerHold, ReleaseHold
from lem.records.journal.task import StateNoted

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.holds import Hold, OwnerWait
    from lem.records.record import Record
    from lem.records.task import Status

ENDED = frozenset(("landed", "dropped", "answered"))


def resumed(record: Record, *, before: Hold | None, now: Moment) -> Record:
    """The record of a parked task with the hold its park put aside, and its status as it
    was."""
    task = record.task
    if isinstance(before, BreakerHold):
        task = breaker_question.renewed(task, before, now)
    elif isinstance(before, OwnerHold):
        task = owner_question.renewed(task, before)
    else:
        task = replace(task, hold=before)
    hold = task.hold
    kind = None if hold is None else str(hold.__struct_config__.tag)
    entry = StateNoted(at=now, status=task.status, hold=kind, line="resumed")
    return replace(record, task=task, journal=(*record.journal, entry))


def left(hold: Hold | None, status: Status) -> Hold | None:
    """What a move to `status` leaves of a hold: the release stop on a drop, and nothing
    else."""
    if status == "dropped" and isinstance(hold, ReleaseHold):
        return hold
    return None


def moved(record: Record, *, status: Status, line: str, now: Moment) -> Record:
    """The record with the task in `status` since `now`, its hold as the move leaves it, and
    the move in its journal; a move to the status it is in writes the line alone."""
    task = record.task
    hold = left(task.hold, status)
    since = task.since if status == task.status else now
    entry = StateNoted(at=now, status=status, line=line)
    changed = replace(task, status=status, since=since, hold=hold)
    return replace(record, task=changed, journal=(*record.journal, entry))


def waiting(
    record: Record,
    *,
    on: OwnerWait,
    line: str,
    now: Moment,
    explainer: str | None = None,
) -> Record:
    """The record with the owner's wait `on`, whose line the stage says, and the explainer page
    it accepted (a plan's); a wait of the criteria is their newest wait for his yes too, which
    an approval ends."""
    task = record.task
    hold = OwnerHold(on=on, line=line, since=now, explainer=explainer)
    if on == "criteria":
        criteria = replace(task.criteria, waited=Waited(since=now))
        task = replace(task, criteria=criteria)
    entry = StateNoted(at=now, status=task.status, hold="owner", line=line)
    return replace(
        record,
        task=replace(task, hold=hold),
        journal=(*record.journal, entry),
    )
