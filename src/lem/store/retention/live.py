"""The panels of a task that has not ended, which retention keeps whatever their date.

`lem cast run-dir SLUG` names a task's panel `panels/DAY-SLUG`, and a second panel of the task
`DAY-SLUG-SUFFIX` (its refusal of a repeat says "add a suffix to the slug"). A task has ended
only when its record reads, this Lem may write it, and it says landed, answered or dropped: a
task folder whose record does not read, or that a newer release or another form wrote, may be
live, so its panels stay until a Lem that reads it says it ended. This is why the set is taken
from the folder names under `tasks/` and not from `old.records_of`, which leaves those tasks
out. A shorter slug that is live keeps the panels of a longer one too: in doubt a panel stays.
"""

from typing import TYPE_CHECKING

from lem.kernel import release
from lem.kernel.errors import Fault, Refusal
from lem.store import tasks
from lem.store.retention.rules import ENDED

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

TASKS = "tasks"
# A dated folder's name is `YYYY-MM-DD-` and the rest (`folders.DAY_NAME`).
DAY = len("YYYY-MM-DD-")


def unowned(top: Path, entries: list[Path]) -> list[Path]:
    """The panel folders of `entries` that no task of the state folder `top` that has not
    ended owns."""
    slugs = live(top)
    return [entry for entry in entries if not owned(entry.name[DAY:], slugs)]


def owned(rest: str, slugs: frozenset[str]) -> bool:
    """Whether a panel's name after its day is one of `slugs`, or one and a suffix after `-`."""
    named = f"{rest}-"
    return any(named.startswith(f"{slug}-") for slug in slugs)


def live(top: Path) -> frozenset[str]:
    """The names of the task folders of `top` whose record does not read as ended."""
    folder = top / TASKS
    if not folder.is_dir():
        return frozenset()
    names = [one.name for one in folder.iterdir() if one.is_dir()]
    return frozenset(name for name in names if not ended(top, name))


def ended(top: Path, name: str) -> bool:
    """Whether the task folder `name` holds a record that reads, that this Lem may write, of
    that task, and that says the task ended; a record that is a link reads as nothing."""
    record = writable(top, name)
    if record is None:
        return False
    task = record.task
    return task.slug == name and task.status in ENDED


def writable(top: Path, name: str) -> Record | None:
    """The record of the task folder `name` when it reads and this Lem may write it."""
    if (top / TASKS / name / tasks.RECORD).is_symlink():
        return None
    try:
        record = tasks.read(top, name)
    except Refusal, Fault, OSError:
        return None
    try:
        tasks.writable(record, release.running())
    except Refusal:
        return None
    return record
