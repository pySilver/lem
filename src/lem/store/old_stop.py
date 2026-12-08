"""The release stop of an older Lem, read gone (the owner's ruling of 2026-12-08, "The task runs
on").

Lem 0.4.27 and the releases before it stopped a task begun two releases back with the hold
`release` (`ReleaseHold`), which a drop and a resume cleared. No release stops a task now, so a
task that is not ended and holds that hold reads with no hold, and with a state entry of its
status that says so. Every read of a record passes here (`task_file.read`), a command's and a
scan's, so the board's queue and "Waits for you" see the task as running, and the next write of
any command keeps that form.

The stop put no state entry of its own and replaced any hold, a park too, and no move can follow
a park (`model/task/table.py`, `held_refusal`). So when the journal's newest state entry is the
owner's park, the park comes back with that entry's moment and its line as his words, with no
hold put aside, which the stop lost. The entry takes the stop's own moment, so that each read
gives the same record and the store reads no clock.

An ended task keeps the hold: the resume of a dropped one reads it (`app/tasks/resume.py`).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.records.holds import Parked, ReleaseHold
from lem.records.journal.task import StateNoted

if TYPE_CHECKING:
    from lem.records.journal.entry import Entry
    from lem.records.record import Record

# The line of the state entry that the read adds.
LINE = "the release stop is gone: the task runs on"
ENDED = frozenset(("landed", "dropped", "answered"))
PARKED = "parked"


def park_of(journal: tuple[Entry, ...]) -> StateNoted | None:
    """The journal's newest state entry, when it is the owner's park."""
    states = [entry for entry in journal if isinstance(entry, StateNoted)]
    if states and states[-1].hold == PARKED:
        return states[-1]
    return None


def gone(record: Record, stop: ReleaseHold) -> Record:
    """The record with `stop` gone: the park it replaced back, or no hold, and the state
    entry that says so at the stop's moment."""
    park = park_of(record.journal)
    hold = None
    if park is not None:
        hold = Parked(since=park.at, words=park.line)
    entry = StateNoted(
        at=stop.since,
        status=record.task.status,
        hold=None if park is None else PARKED,
        line=LINE,
    )
    task = replace(record.task, hold=hold)
    return replace(record, task=task, journal=(*record.journal, entry))


def read(record: Record) -> Record:
    """The record, with an older Lem's stop on a task that is not ended read gone."""
    stop = record.task.hold
    if not isinstance(stop, ReleaseHold) or record.task.status in ENDED:
        return record
    return gone(record, stop)
