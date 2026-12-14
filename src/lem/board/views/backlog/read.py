"""The read of the backlog (`board.backlog` on `main`): the items of the backlog folder of the
main checkout, and beside them each item the owner's Keep wrote in a review, each with its head
and whether the place in the code it names is still there. His Keep writes its item into Lem's
state folder (`.lem/state/backlog/`); the review's record of its findings names it as kept
(`store/review_findings.py`), and no other file of that folder is an item of the backlog: an old
proposal of the night, the retro or the scan stays out. A kept finding whose item is gone, as a
task that built it removes it, names no item.

It is one of the views' reads, like `gather.py`, and changes nothing. A file that does not read
is an entry that says why, never a read that stops.
"""

import re
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.board.views.backlog import head
from lem.board.views.backlog_read import Entry, Shelved
from lem.kernel.errors import Fault
from lem.store import places, review_findings

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from lem.board.views.world import Place

MARKDOWN = ".md"
PATTERN = f"*{MARKDOWN}"
LEAVES = "the path leaves the repository"
GONE = "the file is not there"
UNREADABLE = "the file cannot be read"
NO_HEADING = "the heading is not in the file"
# The title and the key of the review's record of its findings when it does not read.
FINDINGS = "The review's findings"
FINDINGS_KEY = "-findings"
# The path of each item the review's record names as kept, and the item of each that is there.
type Kept = tuple[tuple[str, ...], tuple[Entry, ...]]


def read(checkout: Path, place: Place, now: datetime) -> Shelved:
    """The backlog of the main checkout `checkout` at the minute `now`: the items of its
    backlog folder, then the items the owner kept."""
    folder = place.backlog
    named, kept = kept_entries(checkout)
    found = (*entries(checkout, folder), *kept)
    return Shelved(folder=folder, entries=found, kept=named, read=now)


def kept_entries(checkout: Path) -> Kept:
    """The path of each item that the review's record names as kept, and the item of each
    that is there; a record that does not read is one item that says why."""
    try:
        found = review_findings.read(checkout / places.STATE)
    except (Fault, OSError) as error:
        return (), (unread(error),)
    named = review_findings.kept_items(found)
    there = (path for path in named if (checkout / path).is_file())
    return named, tuple(kept_entry(checkout, path) for path in there)


def kept_entry(checkout: Path, path: str) -> Entry:
    """The item the owner kept at `path`, under the key `-STEM`, so that it meets no item of
    the backlog folder."""
    return entry(checkout, path, key=f"-{stem_of(path)}")


def unread(error: Fault | OSError) -> Entry:
    """The review's record of its findings as an item that says why it does not read."""
    why = str(error)
    if isinstance(error, OSError):
        why = error.strerror or why
    path = review_findings.path_of(places.STATE).as_posix()
    return Entry(path=path, key=FINDINGS_KEY, title=FINDINGS, bad=why)


def entries(checkout: Path, folder: str) -> tuple[Entry, ...]:
    """The items of the backlog folder `folder`, by name. A file named `.md` alone is no
    item."""
    place = checkout / folder
    if not place.is_dir():
        return ()
    found = (path.name for path in place.glob(PATTERN))
    names = sorted(name for name in found if name != MARKDOWN)
    paths = (f"{folder}/{name}" for name in names)
    return tuple(entry(checkout, path) for path in paths)


def entry(checkout: Path, path: str, key: str | None = None) -> Entry:
    """The item at `path`, which may not read, under the key `key`, else of its stem."""
    stem = stem_of(path)
    whose = Entry(path=path, key=key or stem)
    try:
        raw = (checkout / path).read_text(encoding="utf-8", errors="replace")
    except OSError as error:
        # a link to a file that moved, or a folder with an item's name: shown, not hidden
        why = error.strerror or str(error)
        return replace(whose, title=stem, bad=why)
    return headed(checkout, whose, head.parse(raw))


def headed(checkout: Path, whose: Entry, parsed: head.Head | str) -> Entry:
    """The item with its head, or with why its head does not read."""
    stem = stem_of(whose.path)
    if isinstance(parsed, str):
        return replace(whose, title=stem, bad=parsed)
    where = parsed.where
    return replace(
        whose,
        worth=parsed.worth,
        where=where,
        added_on=parsed.added,
        title=parsed.title or stem,
        text=parsed.text,
        where_problem=where_problem(checkout, where) if where else None,
    )


def stem_of(path: str) -> str:
    """The file's name without `.md`."""
    return path.rpartition("/")[2].removesuffix(MARKDOWN)


def where_problem(root: Path, where: str) -> str | None:
    """What of an item's `where` (`PATH` or `PATH:SYMBOL`) no longer resolves under `root`."""
    path, _, symbol = where.partition(":")
    path, symbol = path.strip(), symbol.strip()
    if not path:
        return None
    target = root / path
    if not target.resolve().is_relative_to(root.resolve()):
        return LEAVES
    if not target.exists():
        return GONE
    if not symbol or target.is_dir():
        return None
    return symbol_problem(target, symbol)


def symbol_problem(target: Path, symbol: str) -> str | None:
    """What of `symbol` the file lacks: a markdown heading, else each dotted part as a word."""
    try:
        text = target.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return UNREADABLE
    if target.suffix == MARKDOWN:
        return None if symbol in text else NO_HEADING
    missing = [
        part
        for part in symbol.split(".")
        if part and not re.search(rf"\b{re.escape(part)}\b", text)
    ]
    if not missing:
        return None
    named = ".".join(missing)
    return f"not in the file: {named}"
