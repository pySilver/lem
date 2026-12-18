"""The night's word of a task that went on after its breaker, read from a record of the release
before.

A night's open writes its word, `mode` `alone`, with the moment the task opened
(`app/tasks/opening.py`), and for a record with no `autonomous` the night's path holds while
that word is the task's (`model/owner/way.py`, `nights_word`). Lem 0.4.24 and every release
before it had no "go alone" of the owner's, and its go-on after a breaker
(`model/task/resumes.py`, `breaker_task`) kept the first open's moment as the word's while it
set `opened` to the go-on. So a night's go-on that such a release wrote holds the night's word
with a moment before its own open: it is read with the moment of its open, as the go-on of this
release writes it, and keeps the night's path. Its next write keeps that form.

A go-on keeps its task's release, and the owner's own "go alone" can predate the open too. Only
`went_on` names the release that wrote the go-on. Read a marked record as it is.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.release import newer

if TYPE_CHECKING:
    from lem.records.record import Record

# The last release whose go-on after a breaker kept the moment of the night's first open.
CARRIED_OPEN = "0.4.24"


def carried_open(record: Record) -> bool:
    """Whether the record is a night's go-on that `CARRIED_OPEN` or a release before it wrote,
    with no mark `went_on`, whose word is the night's with the moment of the first open, before
    its own."""
    task = record.task
    if isinstance(record.went_on, str) or newer(record.release, CARRIED_OPEN):
        return False
    if task.night is None or task.resumed_from is None or task.mode != "alone":
        return False
    return task.mode_since is not None and task.mode_since < task.opened


def read(record: Record) -> Record:
    """The record, with the night's word of a go-on that `CARRIED_OPEN` or before wrote at the
    moment of its own open."""
    if not carried_open(record):
        return record
    task = record.task
    return replace(record, task=replace(task, mode_since=task.opened))
