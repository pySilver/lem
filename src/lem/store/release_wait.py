"""The hold of a release, read gone once a newer Lem runs
(`docs/plans/2026-12-11-owner-refusals-hold-the-task.md`, criterion 8).

A refusal that only a release of Lem clears (Lem's own lines make the body of a pull request too
long) puts a `Blocked` hold with the old keys only, whose `why` opens with "waits for a release
of Lem after VERSION:" (`model/landing/waits_for.py`), so that the release before reads it as any
block. When the release that runs is newer than VERSION, the task reads with no hold and with a
state entry of its status that says so. Every read of a record passes here (`task_file.read`), a
command's and a scan's, so every command and the board see the task running on the newer Lem at
once, and the next write of any command keeps that form, as for the release stop of an older Lem
(`old_stop.py`). The entry takes the hold's own moment, so that each read gives the same record
and the store reads no clock; the board's server then wakes the task's session once with
`lem: SLUG lifted` (`board/duties/lifted.py`).

The rule (`lifted`) takes the running release as an argument; `read` asks `kernel/release.running`
for it only when the record holds such a hold.
"""

import re
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel import release
from lem.records.holds import Blocked
from lem.records.journal.task import StateNoted

if TYPE_CHECKING:
    from lem.records.holds import Hold
    from lem.records.record import Record

# The opening of the `why` of a hold of a release, before the release it waits to be passed.
OPENING = "waits for a release of Lem after"
FORM = re.compile(rf"{OPENING} (\d+(?:\.\d+)*): ")
# The line of the state entry that the read adds.
LINE = "a newer Lem runs: the hold for a release is gone"


def waited(hold: Hold | None) -> str | None:
    """The release that the hold of a release waits to be passed, as `0.4.29`; None for
    another hold or none."""
    if not isinstance(hold, Blocked):
        return None
    found = FORM.match(hold.why)
    return None if found is None else found[1]


def lifted(record: Record, running: str) -> Record:
    """The record with its hold of a release gone and the state entry that says so at the
    hold's moment, when the release `running` is newer than the one it waits on; else the
    record as it is."""
    task = record.task
    hold = task.hold
    waits = waited(hold)
    if waits is None or hold is None or not release.newer(running, waits):
        return record
    entry = StateNoted(at=hold.since, status=task.status, line=LINE)
    return replace(
        record, task=replace(task, hold=None), journal=(*record.journal, entry)
    )


def read(record: Record) -> Record:
    """The record, with a hold of a release read gone when the Lem that runs is newer."""
    if waited(record.task.hold) is None:
        return record
    return lifted(record, release.running())
