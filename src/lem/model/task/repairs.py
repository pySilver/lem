"""The repair of a task's record that this release cannot read, as `lem task repair` writes it
(the owner's ruling of 2026-12-08, "The task runs on": the task's own session repairs the record
and goes on).

The session's file names the task, the release and the revision of the old body, and its changes
on the old body's JSON (`repair_changes.py`). A whole record in place of the changes is for an
old body whose JSON does not parse, where no value is left to keep, and only with a block that
waits for the owner (`app/tasks/repair_file.py`).

The repair is a decision `Taken` by `lem`, not an unsettled pick of the lead: the pull request
lists it as Lem's, with what it changed and why. A repair that lost a part of the record holds
the task `Blocked` with the mark `repaired`, which only the owner's go on lifts
(`model/task/table.py`, `held_refusal`), and a drop ends. A task that ended (dropped, landed or
answered) takes the repair and its decision too, since a step that needs every record refuses
while one does not read (`store/tasks.py`, `every`); it waits for nothing, so it keeps its status
and its hold, and takes no block: the repair's why names what is lost.
"""

from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.decisions import book
from lem.model.task.repair_changes import Change
from lem.records.base import Frozen
from lem.records.decisions import Taken
from lem.records.holds import Blocked
from lem.records.journal.task import StateNoted

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.record import Record

# The fix of a repair's block, which "Waits for you" shows (criterion 5).
FIX = "the owner confirms or helps in the task's session, or drops it"
CONFIRMED = "the owner's go on: the repaired record is confirmed"
WHOLE = "the whole record, written anew from what could be read"


class Asked(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The repair's file: the task, the release and the revision of the old body, and its
    changes or a whole record."""

    task: str
    release: str
    revision: int
    changes: tuple[Change, ...] = ()
    record: object | msgspec.UnsetType = msgspec.UNSET


class Repair(Frozen, frozen=True, kw_only=True):
    """What a repair writes beside the repaired record: the release that writes it, why, what
    each change did in plain words, and the block's line when a part is lost."""

    running: str
    why: str
    said: tuple[str, ...] = ()
    blocked: str | None = None


def repaired(record: Record, *, repair: Repair, now: Moment) -> Record:
    """The repaired record with the repair's decision by `lem`, and with a block's line the
    block that waits for the owner's go on, but on a task that ended."""
    task = record.task
    decision = Taken(
        id=len(task.decisions) + 1,
        at=now,
        what=f"the record of {task.slug} was brought to the form of Lem {repair.running}",
        chose="; ".join(repair.said) or WHOLE,
        why=repair.why,
        by="lem",
    )
    record = book.appended(record, decision, now)
    if repair.blocked is None or task.status in book.ENDED:
        return record
    return blocked(record, repair.blocked, now)


def blocked(record: Record, line: str, now: Moment) -> Record:
    """The record held blocked with `line` until the owner's go on, and the block in its
    journal."""
    task = record.task
    entry = StateNoted(at=now, status=task.status, hold="blocked", line=line)
    hold = Blocked(why=line, fix=FIX, since=now, repaired=True)
    return replace(
        record, task=replace(task, hold=hold), journal=(*record.journal, entry)
    )


def confirmed(record: Record, *, now: Moment) -> Record:
    """The record with the block of a repair lifted by the owner's go on, and his go on in the
    journal; refused for a task that holds no such block."""
    task = record.task
    hold = task.hold
    if not isinstance(hold, Blocked) or not hold.repaired:
        raise Refusal(
            "no-repair-block",
            f"{task.slug} holds no block of a record repaired with a loss",
            f"lem task show {task.slug} says what it waits for",
        )
    entry = StateNoted(at=now, status=task.status, line=CONFIRMED)
    return replace(
        record, task=replace(task, hold=None), journal=(*record.journal, entry)
    )
