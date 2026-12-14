"""The task records of the state folder that one run of retention reads, and an old ended task
read again under its lock before anything of it goes (`rechecked`): the same record, at the
revision the run read, and still old by its sessions, else it stays. The whole wipe of an old
task (`wipe.py`) and the cut of a young one (`app/retention/cut.py`) take both.
"""

from typing import TYPE_CHECKING

from lem.kernel import release
from lem.kernel.errors import Fault, Refusal
from lem.store import tasks
from lem.store.retention import activity, files

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from lem.records.record import Record

TASKS = "tasks"


def records_of(removal: files.Removal) -> list[Record]:
    """Every task record of the state folder that reads; a link, and a folder whose record
    does not read, are named among what was skipped."""
    folder = removal.top / TASKS
    if removal.link(folder) or not folder.is_dir():
        return []
    names = sorted(folder.iterdir())
    entries = [one for one in names if not removal.link(one)]
    folders = [one for one in entries if one.is_dir()]
    found = [read(removal, one) for one in folders]
    return [record for record in found if record is not None]


def read(removal: files.Removal, folder: Path) -> Record | None:
    """The record of the task folder `folder`, or None when it does not read, which is
    named."""
    if removal.link(folder / tasks.RECORD):
        return None
    try:
        record = tasks.read(removal.top, folder.name)
    except (Refusal, Fault, OSError) as error:
        removal.skip(folder, f"its task.json does not read: {error}")
        return None
    slug = record.task.slug
    if slug != folder.name:
        removal.skip(folder, f"its task.json names {slug}")
        return None
    try:
        tasks.writable(record, release.running())
    except Refusal as refusal:
        removal.skip(folder, refusal.why)
        return None
    return record


def rechecked(
    removal: files.Removal, folder: Path, record: Record, cutoff: datetime
) -> Record | None:
    """The same old, writable task, if no writer or session got there first."""
    current = read(removal, folder)
    if current is None:
        return None
    if current.revision != record.revision:
        removal.skip(
            folder,
            f"{folder.name} is at revision {current.revision}, not {record.revision}",
        )
        return None
    if activity.call_of(removal.top, current, cutoff) != "old":
        return None
    return current
