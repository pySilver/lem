"""The whole wipe of the old ended tasks that no live step needs (task 2 of
`docs/plans/2026-12-13-ended-task-goes-whole-after-keep-days.md`, criteria 1 and 3): the store's
part, which `app/retention/run.py` gives the last check of a live step (`Need`).

One run, under the workspace lock (`store/workspace.py`, `LOCK`):

1. Each folder that a stopped run left in `gone/` is listed with its slug and its STAMP
   (`gone.py`): its lines go in step 4, and step 5 deletes it.
2. Every record is read again (`tasks.every`). A record that does not read stops every removal of
   the run, named under `skipped`, since it may name any task; a readable record of a newer
   release is one that may need a task.
3. For each old task the caller found no live step for in its own read, under the task's lock:
   its record is read again, at the revision of that read and still old by its sessions
   (`old.rechecked`), and `Need` on the records of step 2 finds no live step (the rule of
   `model/retention/needed.py`, with git's worktree list read now); then its folder is renamed
   to `gone/SLUG@STAMP`, and the task's lock is left.
4. The lines of each task of step 1 and of each task renamed in step 3, in the two logs up to its
   STAMP, go (`task_logs.without`).
5. Each folder of step 1 is deleted whole.

Then the workspace lock is left, and each folder renamed in step 3 is deleted whole.

The order of the locks is the workspace's, then a task's: nothing here takes the workspace lock
while it holds a task's lock, as `workspace.claimed` takes the workspace lock and then
`tasks.create` the task's, and a log's short lock is taken with no task's lock held, as a writer
takes it inside `tasks.update_held` with no workspace lock. A writer of a dependency (`lem task
read --after`, a red-base hold, the open of a resumed task or of a feature's part) takes the
workspace lock too, so the last check sees what it wrote, or the writer finds no task.

A dry run takes no lock and changes nothing: it says what would go.
"""

from contextlib import AbstractContextManager, nullcontext
from dataclasses import dataclass
from typing import TYPE_CHECKING

import msgspec

from lem.kernel import locks
from lem.kernel.errors import Refusal
from lem.store import places, task_logs, tasks, workspace
from lem.store.retention import gone, old
from lem.store.retention.answer import Deleted, Needed

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence
    from datetime import datetime
    from pathlib import Path

    from lem.records.record import Record
    from lem.store.retention.answer import Pruned
    from lem.store.retention.files import Removal

# Why a live step needs the old task of the record, given every record of the last read, or
# None; a Refusal when the check cannot be made, which keeps the task and is named as skipped.
type Need = Callable[[Record, tuple[Record, ...]], str | None]
# A folder renamed out of `tasks/` (or, in a dry run, one that would be), and its task's status.
type Moved = tuple[gone.Left, str]
type Checked = Moved | Needed | None
type Needs = tuple[Needed, ...]
# The moment each task's folder left `tasks/`, by its slug: the bound of its lines in the logs.
type Bounds = dict[str, datetime]


@dataclass(frozen=True, kw_only=True, slots=True)
class Checks:
    """What the last checks of one run found: each folder renamed out of `tasks/`, and each
    task a live step needs."""

    moved: tuple[Moved, ...] = ()
    needed: Needs = ()


@dataclass(frozen=True, kw_only=True, slots=True)
class Last:
    """The last check of one run: its removals, every record read again under the workspace
    lock, the rule of a live step, the cutoff of `state.keep_days` and the run's moment."""

    removal: Removal
    every: tuple[Record, ...]
    need: Need
    cutoff: datetime
    now: datetime

    def of(self, record: Record) -> Checked:
        """Under the task's lock, the task read again and checked; its folder renamed out of
        `tasks/` when no live step needs it, else what needs it, or None when it stays for
        another reason (named, or new activity)."""
        folder = self.removal.top / old.TASKS / record.task.slug
        lock = folder / tasks.LOCK
        if not reachable(self.removal, folder, lock):
            return None
        with nullcontext() if self.removal.dry else locks.held(lock):
            return self.locked(folder, record)

    def locked(self, folder: Path, record: Record) -> Checked:
        """The check of the task of `folder` while its lock is held."""
        current = old.rechecked(self.removal, folder, record, self.cutoff)
        if current is None:
            return None
        try:
            why = self.need(current, self.every)
        except Refusal as refusal:
            self.removal.skip(folder, refusal.why)
            return None
        if why is not None:
            return Needed(task=folder.name, why=why)
        return renamed(self.removal, folder, current, self.now)


def wiped(
    removal: Removal, counts: Pruned, aged: Sequence[Record], need: Need, now: datetime
) -> Pruned:
    """Delete whole each task of `aged` that no live step needs at its last check, and finish
    what a stopped run left in `gone/`, at `now`; the run's answer with what went and what a
    live step keeps. With no old task and nothing in `gone/`, it takes no lock."""
    if not aged and not gone.waiting(removal.top):
        return counts
    with held(removal):
        left = gone.left(removal)
        found = checks_of(removal, counts.before, aged, need, now)
        lines = without(removal, bounds_of(left, found.moved))
        finished = [deleted_of(removal, one, None) for one in left]
    went = [deleted_of(removal, *one) for one in found.moved]
    return added(counts, (*finished, *went), found.needed, lines)


def held(removal: Removal) -> AbstractContextManager[object]:
    """The workspace lock, or nothing in a dry run."""
    if removal.dry:
        return nullcontext()
    return locks.held(places.locks_folder(removal.top) / workspace.LOCK)


def checks_of(
    removal: Removal,
    cutoff: datetime,
    aged: Sequence[Record],
    need: Need,
    now: datetime,
) -> Checks:
    """The last check of each task of `aged`, on every record read again now; none when one
    of them does not read, which is named."""
    if not aged:
        return Checks()
    try:
        every = tasks.every(removal.top)
    except Refusal as refusal:
        why = f"no old ended task goes in this run: {refusal.why}"
        removal.skip(removal.top / old.TASKS, why)
        return Checks()
    last = Last(removal=removal, every=every, need=need, cutoff=cutoff, now=now)
    checked = [last.of(one) for one in aged]
    return Checks(
        moved=tuple(one for one in checked if isinstance(one, tuple)),
        needed=tuple(one for one in checked if isinstance(one, Needed)),
    )


def reachable(removal: Removal, folder: Path, lock: Path) -> bool:
    """Whether the task's folder is no link and still there, and its lock lies inside the
    state folder: a folder another run renamed under the workspace lock is not."""
    if removal.link(folder) or not folder.is_dir():
        return False
    return removal.inside(lock)


def renamed(removal: Removal, folder: Path, record: Record, now: datetime) -> Checked:
    """The folder renamed to `gone/SLUG@STAMP`, or as it would be in a dry run."""
    target = folder if removal.dry else gone.moved(removal, folder, now)
    if target is None:
        return None
    return (target, folder.name, now), record.task.status


def bounds_of(left: list[gone.Left], moved: tuple[Moved, ...]) -> Bounds:
    """The bound of each task's lines in the two logs: the moment its folder left `tasks/`."""
    folders = (*left, *(one for one, _ in moved))
    return {slug: moment for _, slug, moment in folders}


def without(removal: Removal, bounds: Bounds) -> int:
    """Remove the lines of the tasks of `bounds` from the two logs, each up to its bound; how
    many went. With no bound it reads neither log."""
    if not bounds:
        return 0
    return sum(
        task_logs.without(removal.top, name, bounds, dry=removal.dry)
        for name in task_logs.LOGS
    )


def deleted_of(removal: Removal, left: gone.Left, status: str | None) -> Deleted:
    """Delete the folder of `left` whole, and what went."""
    folder, slug, _ = left
    count, size = gone.deleted(removal, folder)
    return Deleted(task=slug, status=status, files=count, bytes=size)


def added(
    counts: Pruned, deleted: tuple[Deleted, ...], needed: Needs, lines: int
) -> Pruned:
    """The run's answer with the tasks deleted and their files, bytes and lines, and those a
    live step needs."""
    files = sum(one.files for one in deleted)
    size = sum(one.bytes for one in deleted)
    return msgspec.structs.replace(
        counts,
        deleted=(*counts.deleted, *deleted),
        needed=(*counts.needed, *needed),
        lines=counts.lines + lines,
        files=counts.files + files,
        bytes=counts.bytes + size,
    )
