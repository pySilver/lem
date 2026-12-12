"""The stamp of a file and the digest of many: what proves a fact read from files unchanged while
the files stay (the board's version, the settings kept by `settings/views_kept.py`).

A stamp is the file's name, inode, size and modification time, read through a link: a whole
write (`files.write_whole`) writes at a link's target and replaces the file by a rename, which
gives it a new inode, so the stamp of the link itself would not move.
"""

import hashlib
from typing import TYPE_CHECKING

import msgspec

if TYPE_CHECKING:
    import os
    from collections.abc import Iterable
    from pathlib import Path

DIGITS = 16

type Stamp = tuple[str, int, int, int]


def stamped(path: Path) -> Stamp | None:
    """A file's name, inode, size and modification time, through a link. A link whose target is gone
    or cannot be reached is stamped as the link; a path that is not there stamps as nothing.
    The watch stamps every watched file each second, so this reads the file once, with no
    more work around the read than it needs."""
    try:
        facts = followed(path)
    except FileNotFoundError, NotADirectoryError:
        return None
    return (str(path), facts.st_ino, facts.st_size, facts.st_mtime_ns)


def followed(path: Path) -> os.stat_result:
    """The facts of `path` through a link, or of the link itself when its target is gone or
    cannot be reached (a loop of links)."""
    try:
        return path.stat()
    except OSError:
        return path.lstat()


def digest(paths: Iterable[Path], revision: str = "") -> str:
    """A version of the files `paths` and of the words `revision` beside them. The stamps are
    written as JSON, which msgspec writes in a sixth of the time `repr` takes: 0.18 ms against
    1.09 ms for the 1,679 files the watch stamps each second (the measuring world of task
    lighter-board-server, 300 runs, 2026-12-12)."""
    return sealed(map(stamped, paths), revision)


def sealed(stamps: Iterable[Stamp | None], revision: str = "") -> str:
    """A version of the stamps `stamps`, read already, and of the words `revision` beside them;
    a path that was not there (None) counts as nothing, as in `digest`."""
    found = sorted(filter(None, stamps))
    shown = msgspec.json.encode((found, revision))
    return hashlib.sha256(shown).hexdigest()[:DIGITS]
