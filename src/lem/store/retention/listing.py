"""One walk of a task's folder into a listing of each plain file in it: its path in the folder,
its bytes and the moment of its last write. The cut of a young ended task (`app/retention/`)
walks a folder once and takes all three from the listing: its quiet test the moments, the list
of permitted files the paths, and its count the bytes. No link is followed: a link, to a folder
or to a file, and anything that is no plain file stay out of the listing, so nothing removes
them. They are not named among what was skipped, since the cut walks a quiet folder again each
hour and a second run says nothing. A file that something makes after the walk is in no
listing, so the cut leaves it.

Before the cut removes a listed file, it reads that file's last write again (`written`): a write
after the walk is activity, and stops the cut of the folder.
"""

import os
import stat
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lem.store.retention.files import Removal
    from lem.store.retention.trees import Walked


@dataclass(frozen=True, kw_only=True, slots=True)
class Listed:
    """A plain file of a task's folder: its path in the folder in POSIX form, its bytes, and
    the moment of its last write."""

    path: str
    size: int
    written: datetime


def listing(removal: Removal, folder: Path) -> tuple[Listed, ...]:
    """Each plain file under `folder`, walked once with no link followed."""
    found: list[Listed] = []
    for walked in os.walk(folder):
        found.extend(listed_in(removal, folder, walked))
    return tuple(found)


def listed_in(removal: Removal, folder: Path, walked: Walked) -> list[Listed]:
    """The plain files of one folder of the walk of `folder`, which follows no link to a
    folder."""
    at, _, names = walked
    found = (listed(removal, folder, Path(at) / name) for name in names)
    return [one for one in found if one is not None]


def listed(removal: Removal, folder: Path, path: Path) -> Listed | None:
    """The file at `path` as the listing holds it; None for one that went during the walk, one
    that does not read (named among what failed), a link and no plain file."""
    try:
        facts = path.lstat()
    except FileNotFoundError:
        return None
    except OSError as error:
        removal.fail(path, error)
        return None
    if not stat.S_ISREG(facts.st_mode):
        return None
    return Listed(
        path=path.relative_to(folder).as_posix(),
        size=facts.st_size,
        written=moment(facts.st_mtime),
    )


def written(path: Path) -> datetime | None:
    """The moment of the last write of the file at `path`, read again now; None when it is
    gone."""
    try:
        return moment(path.lstat().st_mtime)
    except FileNotFoundError:
        return None


def moment(seconds: float) -> datetime:
    """A file's time of last write as a moment in UTC."""
    return datetime.fromtimestamp(seconds, tz=UTC)
