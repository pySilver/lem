"""The files of a told send, `told/KIND-DAY-N.md` and `told/KIND-DAY-N.json` of the state folder,
and which proposal a line of the `.md` file belongs to.

`N` counts the sends of one day's record, since a night or a retro may add to a day after a send
of it (`adding.appended`). The `.md` file is written once, before its send, and never again, so
it is the version the owner's Inbox keeps, and every line of his note points into it. Its
headings are Lem's only: the title, then one `## NAME` for each proposal (`names.name_of`), and
every text of a proposal or of the reviewer goes in as a quote, `> ` before each line. So the
proposal of a line is the nearest Lem heading at or above it (the plan of 2026-12-05, decision
10): a note on a heading is a note on its proposal, and a note on the title's lines is on none.

The folder is apart from `night/`, `retros/` and `scans/`, whose every `*.json` `days.every`
reads as a day's record (the release before reads no `scans/`).
"""

import datetime as dt
import re
from typing import TYPE_CHECKING

from lem.addons.proposals import names
from lem.addons.proposals.record import Kind
from lem.records.base import Frozen

if TYPE_CHECKING:
    from pathlib import Path

# The folder of the told sends in the state folder.
FOLDER = "told"
STEM = re.compile(r"(night|retro)-(\d{4}-\d{2}-\d{2})-([1-9]\d*)")


class Stem(Frozen, frozen=True, kw_only=True):
    """One told send by its name: the record's kind and day, and the send's number."""

    kind: Kind
    day: dt.date
    send: int

    @property
    def text(self) -> str:
        """`KIND-DAY-N`, the stem of both files and the send's key in the repository."""
        return f"{self.kind}-{self.day}-{self.send}"


def stem_of(path: Path) -> Stem | None:
    """The send a told file's name gives, or None for a name that is not `KIND-DAY-N`."""
    found = STEM.fullmatch(path.stem)
    if found is None:
        return None
    kind: Kind = "retro" if found[1] == "retro" else "night"
    try:
        day = dt.date.fromisoformat(found[2])
    except ValueError:
        return None
    return Stem(kind=kind, day=day, send=int(found[3]))


def heading_of(name: str) -> str:
    """The Lem heading of the proposal `name` in a told file."""
    return f"## {name}"


def named_by(line: str) -> str | None:
    """The proposal a Lem heading names; None for any other line. A quoted line is the
    proposal's or the reviewer's text, never a heading of the file."""
    if not line.startswith("## "):
        return None
    named = names.parsed(line.removeprefix("## "))
    if named is None:
        return None
    return names.name_of(named.kind, named.day, named.number)


def names_in(text: str) -> tuple[str, ...]:
    """The proposals a told file holds, by their Lem headings, in their order."""
    return tuple(filter(None, map(named_by, text.splitlines())))


def numbers_in(text: str) -> tuple[int, ...]:
    """The numbers of the proposals a told file holds, in their order."""
    parsed = map(names.parsed, names_in(text))
    return tuple(named.number for named in parsed if named is not None)


def proposal_at(text: str, line: int) -> str | None:
    """The proposal that the line `line` (from 1) of the told file `text` belongs to: the
    nearest Lem heading at or above it. None above the first proposal, or past the file."""
    lines = text.splitlines()
    if not 1 <= line <= len(lines):
        return None
    found: str | None = None
    for each in lines[:line]:
        if each.startswith("#"):
            found = named_by(each)
    return found
