"""The cut of a young ended task's folder to its permitted files (`model/retention/permitted.py`).

Under the task's lock (none in a dry run, as the fold of an old task), the record is read again
and must be at the revision of the run's read, with no session start or act after the quiet
cutoff (`store/retention/activity.py`). Then the folder is walked once (`store/retention/
listing.py`): a file of the listing written after the cutoff leaves the whole folder as it is,
the paths of the listing go to the list of permitted files, and each listed path the list does
not keep is removed. Before each removal the file's last write is read again: a write after the
cutoff stops the cut of the folder, the files not yet removed stay, and the next run sees that
write as activity and waits its hour. The cut writes nothing into `task.json`.

A lock file at the top of the folder counts as no write: taking a lock opens its file, and the
first open makes it, the cut's own lock too.
"""

from contextlib import nullcontext
from typing import TYPE_CHECKING

from lem.kernel import clock, locks
from lem.model.retention import permitted
from lem.store import tasks
from lem.store.retention import activity, files, listing, old
from lem.store.retention.answer import Cut, Kept

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import datetime
    from pathlib import Path

    from lem.app.retention.named import Named
    from lem.records.record import Record

LOCKS = ".lock"


def cut_of(
    removal: files.Removal,
    records: Iterable[Record],
    named: Named,
    quiet: datetime,
) -> Cut:
    """Cut each task of `records` to its permitted files, `named` being the paths of each
    task's folder that a kept document names, with no activity after `quiet`; what went."""
    found = (one_cut(removal, one, named, quiet) for one in records)
    cut = tuple(one for one in found if one is not None)
    return Cut(
        tasks=cut,
        files=sum(len(one.files) for one in cut),
        bytes=sum(one.bytes for one in cut),
    )


def one_cut(
    removal: files.Removal,
    record: Record,
    named: Named,
    quiet: datetime,
) -> Kept | None:
    """Recheck the task and cut its folder under the task's lock; what went, or None when
    nothing did."""
    folder = removal.top / old.TASKS / record.task.slug
    path = folder / tasks.LOCK
    if removal.link(folder) or not removal.inside(path):
        return None
    with nullcontext() if removal.dry else locks.held(path):
        current = rechecked(removal, folder, record, quiet)
        if current is None:
            return None
        return thinned(removal, current, named.get(folder.name, frozenset()), quiet)


def thinned(
    removal: files.Removal, record: Record, named: frozenset[str], quiet: datetime
) -> Kept | None:
    """Walk the task's folder once and remove each file of it that the list of permitted files
    does not keep, `named` being the paths a kept document names; what went."""
    folder = removal.top / old.TASKS / record.task.slug
    listed = listing.listing(removal, folder)
    if written_since(listed, quiet):
        return None
    kept = permitted.kept(record, (one.path for one in listed), named)
    doomed = [one for one in listed if one.path not in kept]
    gone = removed(removal, folder, doomed, quiet)
    files.emptied(removal, folder)
    if not gone:
        return None
    return Kept(
        task=record.task.slug,
        status=record.task.status,
        files=tuple(one.path for one in gone),
        bytes=sum(one.size for one in gone),
    )


def rechecked(
    removal: files.Removal, folder: Path, record: Record, quiet: datetime
) -> Record | None:
    """The task's record read again, when it is at the revision of the run's read and no
    session started or acted after `quiet`."""
    current = old.read(removal, folder)
    if current is None:
        return None
    if current.revision != record.revision:
        removal.skip(
            folder,
            f"{folder.name} is at revision {current.revision}, not {record.revision}",
        )
        return None
    if activity.active(folder, quiet):
        return None
    return current


def written_since(listed: Iterable[listing.Listed], quiet: datetime) -> bool:
    """Whether a file of one listing, but a lock file at the folder's top, was written after
    `quiet`."""
    written = (one.written for one in listed if not lock_file(one.path))
    return any(moment > quiet for moment in written)


def lock_file(path: str) -> bool:
    """Whether `path` of a task's folder is a lock file at its top."""
    return "/" not in path and path.endswith(LOCKS)


def removed(
    removal: files.Removal,
    folder: Path,
    doomed: Iterable[listing.Listed],
    quiet: datetime,
) -> list[listing.Listed]:
    """Remove each file of `doomed` in `folder`, its last write read again first: a write after
    `quiet` stops the removals, named among what was skipped. The files that went."""
    gone: list[listing.Listed] = []
    for one in doomed:
        path = folder / one.path
        moment = listing.written(path)
        if moment is None:
            continue
        if moment > quiet:
            removal.skip(path, stopped(folder.name, quiet))
            break
        if removal.removed(path) is not None:
            gone.append(one)
    return gone


def stopped(slug: str, quiet: datetime) -> str:
    """Why the cut of a task's folder stopped at a file."""
    return (
        f"written after {clock.minute(quiet)}: the cut of {slug} stops here, and the next "
        "run waits for an hour with no activity"
    )
