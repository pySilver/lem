"""An ended task's folder on its way out of the state folder: renamed out of `tasks/` in one
rename, then deleted whole (task 2 of
`docs/plans/2026-12-13-ended-task-goes-whole-after-keep-days.md`).

The rename puts the folder at `gone/SLUG@STAMP` in the state folder, beside `tasks/` on the same
file system, so a reader of `tasks/` finds the whole task or none of it. STAMP is the moment of
the run that renamed it, in `clock.compact` form (`20261214T101500Z`): the bound of the task's
lines in the two logs (`store/task_logs.py`), so that a line of a new task of the same slug,
which opens after the rename, stays. A run stopped after the rename leaves the folder in `gone/`
under that name, and the next run finishes it from the name alone: the lines of its slug up to
its STAMP, then the delete. The delete follows no link: a link inside is unlinked, and its
target stays.
"""

import os
import shutil
import stat
from datetime import UTC, datetime
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING

from lem.kernel import clock, files
from lem.store import places

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

    from lem.store.retention.files import Removal

GONE = "gone"
AT = "@"
STAMP = "%Y%m%dT%H%M%SZ"
ODD = "no folder of a task that a prune moved out of tasks/"

# A folder of `gone/`: its path, the slug of its task and the moment it left `tasks/`.
type Left = tuple[Path, str, datetime]


def moved(removal: Removal, folder: Path, now: datetime) -> Path | None:
    """Rename the task folder `folder` to `gone/SLUG@STAMP`, STAMP being `now`; its new path,
    or None when `gone/` is a link or the rename failed, which is named."""
    where = removal.top / GONE
    if removal.link(where):
        return None
    target = where / f"{folder.name}{AT}{clock.compact(now)}"
    try:
        renamed(folder, target)
    except OSError as error:
        removal.fail(folder, error)
        return None
    return target


def renamed(folder: Path, target: Path) -> None:
    """Rename `folder` to `target` in one rename, its folder made, and sync both folders."""
    target.parent.mkdir(exist_ok=True)
    folder.rename(target)
    files.sync_folder(folder.parent)
    files.sync_folder(target.parent)


def waiting(top: Path) -> bool:
    """Whether the folder `gone/` of the state folder `top` holds anything, or is a link, which
    the run then names."""
    where = top / GONE
    if where.is_symlink():
        return True
    return where.is_dir() and any(where.iterdir())


def left(removal: Removal) -> list[Left]:
    """Each folder of `gone/` with its slug and its moment; a link, and an entry of another
    name, are named among what was skipped."""
    where = removal.top / GONE
    if removal.link(where) or not where.is_dir():
        return []
    found = (left_of(removal, entry) for entry in sorted(where.iterdir()))
    return [one for one in found if one is not None]


def left_of(removal: Removal, entry: Path) -> Left | None:
    """The entry of `gone/` as a folder a run left, or None for a link and an entry of another
    name, which are named."""
    if removal.link(entry):
        return None
    named = parsed(entry.name)
    if named is None or not entry.is_dir():
        removal.skip(entry, ODD)
        return None
    return entry, *named


def parsed(name: str) -> tuple[str, datetime] | None:
    """The slug and the moment of a name `SLUG@STAMP`, or None for another name."""
    slug, at, stamp = name.rpartition(AT)
    if not at or not places.SLUG.fullmatch(slug):
        return None
    try:
        moment = datetime.strptime(f"{stamp}+0000", f"{STAMP}%z")
    except ValueError:
        return None
    return slug, moment.astimezone(UTC)


def deleted(removal: Removal, folder: Path) -> tuple[int, int]:
    """Delete `folder` whole, no link followed, and each part that does not go named; how many
    files it held, and their bytes. A dry run deletes nothing."""
    found = held(folder)
    if not removal.dry:
        shutil.rmtree(folder, onexc=partial(failed, removal))
    return len(found), sum(found)


def held(folder: Path) -> list[int]:
    """The bytes of each entry that is no folder under `folder`, a link too (no bytes), with no
    link followed."""
    return [size_of(path) for path in entries(folder)]


def entries(folder: Path) -> Iterator[Path]:
    """Each entry under `folder` that the walk does not go into: a file, or a link."""
    for at, inner, names in os.walk(folder):
        linked = (name for name in inner if Path(at, name).is_symlink())
        yield from (Path(at, name) for name in (*names, *linked))


def size_of(path: Path) -> int:
    """The bytes of a plain file; none for a link, or for an entry gone in the meantime."""
    try:
        facts = path.lstat()
    except OSError:
        return 0
    return facts.st_size if stat.S_ISREG(facts.st_mode) else 0


def failed(
    removal: Removal, _: Callable[..., object], path: str, error: BaseException
) -> None:
    """A part of the delete that failed, named; one gone already is no failure."""
    if isinstance(error, FileNotFoundError):
        return
    if not isinstance(error, OSError):
        raise error
    removal.fail(Path(path), error)
