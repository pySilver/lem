"""`lem task repair`: the task's own session brings a record that this release cannot read to
the current form, and the owner's go on lifts the block of a repair that lost a part of it (the
owner's ruling of 2026-12-08, "The task runs on").

Under the task's lock the command refuses a record that reads, an old body that does not show
its form, release and revision at its start (`record-lost`), one of a newer form or release,
which this Lem would write short (`record-form`, `newer-release`), a file that names another
task, release or revision, and a repaired record that does not read or that names another
(`repair_reads.py`, `repair_file.py`). Each refusal writes nothing. Then the old body stays beside
the record as `task.json.unread-REVISION`, which git ignores with the rest of the state folder,
and the repaired record is written at the next revision with the repair's decision by `lem`, and
with `--blocked` the block only the owner's go on lifts (`model/task/repairs.py`); a task that
ended keeps its status and takes no block.
"""

from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING

from lem.app.decisions import writing
from lem.app.tasks import repair_file, repair_reads
from lem.kernel import clock, files, locks, release
from lem.model.decisions import book
from lem.model.task import repairs
from lem.records.base import Frozen
from lem.store import guard, places, tasks

if TYPE_CHECKING:
    from lem.records.record import Record


class Repaired(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """What a repair wrote: the task, its revision now, the old body's file, the repair's
    decision, the block's line when it waits for the owner, and what the session says."""

    task: str
    revision: int
    kept: str | None = None
    decision: int | None = None
    blocked: str | None = None
    says: str


class Given(Frozen, frozen=True, kw_only=True):
    """The words of a repair: the file's path, why, and the block's line when a part is
    lost."""

    path: str
    why: str
    blocked: str | None = None


def held(state: Path, slug: str, given: Given, asked: repairs.Asked) -> Repaired:
    """The repair under the task's lock: keep the old body, then write the repaired record."""
    ready = repair_reads.prepared(state, slug, asked, given.blocked)
    repair = repairs.Repair(
        running=release.running(), why=given.why, said=ready.said, blocked=given.blocked
    )
    made = repairs.repaired(ready.record, repair=repair, now=clock.now())
    kept = kept_path(ready.path, ready.shown.revision)
    files.write_whole(kept, ready.body)
    written = tasks.update_held(ready.path.parent, ready.record, lambda _: made)
    return repaired_of(written, str(kept), given.blocked)


def repaired_of(written: Record, kept: str, blocked: str | None) -> Repaired:
    """What the repair wrote; a task that ended takes no block."""
    slug = written.task.slug
    status = written.task.status
    waits = None if status in book.ENDED else blocked
    return Repaired(
        task=slug,
        revision=written.revision,
        kept=kept,
        decision=len(written.task.decisions),
        blocked=waits,
        says=said_of(slug, written.revision, waits, status),
    )


def kept_path(path: Path, revision: int) -> Path:
    """Where the old body of revision `revision` stays, beside the record `path`."""
    return path.with_name(f"{tasks.RECORD}.unread-{revision}")


def said_of(slug: str, revision: int, blocked: str | None, status: str) -> str:
    """The line of a repair: the task goes on, waits for the owner, or stays as it ended."""
    if status in book.ENDED:
        return f"the record of {slug} is repaired at revision {revision}; it stays {status}"
    if blocked is None:
        return (
            f"the record of {slug} is repaired at revision {revision}: the task goes on"
        )
    return (
        f"the record of {slug} is repaired at revision {revision} with a loss, and the task "
        f"waits for the owner: {blocked}"
    )


def repaired(folder: Path, slug: str, given: Given) -> Repaired:
    """Repair the record of `slug` by the file `given.path`."""
    where = places.workspace(folder)
    guard.writable(where.state)
    asked = repair_file.asked_of(Path(given.path))
    task_folder = places.task_folder(where.state, slug)
    if not task_folder.is_dir():
        tasks.read(where.state, slug)
    with locks.held(task_folder / tasks.LOCK):
        return held(where.state, slug, given, asked)


def confirmed(folder: Path, slug: str) -> Repaired:
    """Lift the block of a repair that lost a part of the record, on the owner's go on."""
    where = places.workspace(folder)
    change = partial(repairs.confirmed, now=clock.now())
    written = writing.updated(where.state, slug, change)
    return Repaired(
        task=slug,
        revision=written.revision,
        says=f"the owner confirmed the repaired record of {slug}: the task goes on",
    )
