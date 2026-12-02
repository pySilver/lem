"""The holds a task's own commands set and clear: the owner's wait, his park and its resume,
and what a move or a drop leaves of a hold (the design's part 3, "The task: a status and a hold").

Only a task no agent works on is parked: one that waits (queued, planned), one that a hold
keeps still (the owner's answer, a breaker, a block), and a task in its landing (ready, landing,
open, or landed while its cleanup is due), which the owner, or its session on his word, holds on
purpose: its due step is then nobody's (`model/landing/taker.py`). The resume gives back the hold
the park put aside, and the landing's due step with it. A move clears the owner's wait, a breaker
and a block, which the move answers; a drop keeps only the release stop, which the resume of a
dropped task reads.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.task import breaker_question, owner_question
from lem.records.criteria import Waited
from lem.records.holds import Blocked, BreakerHold, OwnerHold, Parked, ReleaseHold
from lem.records.journal.task import StateNoted

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.holds import Hold, OwnerWait
    from lem.records.record import Record
    from lem.records.task import Status

STILL = frozenset(("queued", "planned"))
ENDED = frozenset(("landed", "dropped", "answered"))
# A task in its landing, held on the owner's word.
LANDING = frozenset(("ready", "landing", "open"))
WHY = MappingProxyType(
    {
        "building": "its lead or its investigator works now: park it once it stops, or "
        "drop it",
        "shaping": "its session shapes it now: park it once it waits for him, or drop it",
    }
)


def park_refusal(record: Record) -> Refusal | None:
    """Why the task may not be parked now, or None; a task parked already is no refusal."""
    task = record.task
    if parks(record):
        return None
    status = task.status
    if status in ENDED:
        why = "an ended task stays ended, and its cleanup ran or has nothing to hold"
    else:
        why = WHY.get(status, "nothing of it runs to put aside")
    return Refusal(
        "park",
        f"{task.slug} is {status}, and only a task that no agent works on is parked: {why}",
        f"lem task move {task.slug} dropped --line WHY drops it",
    )


def parks(record: Record) -> bool:
    """Whether the task may be parked: it waits, a hold keeps it still, it is in its landing,
    or it landed and its cleanup has not run."""
    task = record.task
    hold, status = task.hold, task.status
    keeps_still = isinstance(hold, (OwnerHold, BreakerHold, Blocked, Parked))
    if status not in ENDED:
        return status in STILL or status in LANDING or keeps_still
    landing = record.landing
    return status == "landed" and landing is not None and landing.cleaned is None


def parked(record: Record, *, words: str, now: Moment) -> Record:
    """The record with the hold `parked`; a task parked already keeps its park."""
    task = record.task
    if isinstance(task.hold, Parked):
        return record
    refusal = park_refusal(record)
    if refusal is not None:
        raise refusal
    entry = StateNoted(at=now, status=task.status, hold="parked", line=words)
    saved = task.hold
    if not isinstance(saved, (OwnerHold, BreakerHold, Blocked)):
        saved = None
    hold = Parked(since=now, words=words, held=saved)
    return replace(
        record, task=replace(task, hold=hold), journal=(*record.journal, entry)
    )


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


def waiting(record: Record, *, on: OwnerWait, line: str, now: Moment) -> Record:
    """The record with the owner's wait `on`, whose line the stage says; a wait of the
    criteria is their newest wait for his yes too, which an approval ends."""
    task = record.task
    hold = OwnerHold(on=on, line=line, since=now)
    if on == "criteria":
        criteria = replace(task.criteria, waited=Waited(since=now))
        task = replace(task, criteria=criteria)
    entry = StateNoted(at=now, status=task.status, hold="owner", line=line)
    return replace(
        record,
        task=replace(task, hold=hold),
        journal=(*record.journal, entry),
    )
