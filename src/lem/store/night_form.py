"""The night's word of a task that went on after its breaker, read from a record of the release
before (`docs/plans/2026-12-05-go-alone-review-fixes.md`, criterion 1: a night's task with no
word of his since its open keeps the night's path).

A night's open writes its word, `mode` `alone`, with the moment the task opened
(`app/tasks/opening.py`), and for a record with no `autonomous` the night's path holds while
that word is the task's (`model/owner/way.py`, `nights_word`). Lem 0.4.24 and every release
before it had no "go alone" of the owner's, and its go-on after a breaker
(`model/task/resumes.py`, `breaker_task`) kept the first open's moment as the word's while it set
`opened` to the go-on. So a night's go-on that
such a release wrote holds the night's word with a moment before its own open: it is read with
the moment of its open, as the go-on of this release writes it, and keeps the night's path. Its
next write keeps that form.

The release of a record cannot tell that go-on from one of this release: a go-on keeps the
release its task began on (`app/tasks/goes_on.py`, `carried_record`), and a go-on of this release
after the owner's "go alone" of Lem 0.4.26 keeps his word's moment, before its own open, too. So a
go-on of this release carries the mark `went_on`, the release that wrote it, which no go-on copies
from the task it goes on from, and a record with that mark is read as it is. A release that no
longer reads the records of 0.4.24 drops this read, and may drop the mark with it.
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
