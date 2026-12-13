"""The files of a told send, `told/KIND-DAY-N.md` and `told/KIND-DAY-N.json` of the state folder,
and which proposal a line of the `.md` file belongs to.

`N` counts the sends of one day's record, since a night or a retro may add to a day after a send
of it (`adding.appended`). The `.md` file is written once, before its send, and never again, so
it is the version the owner's Inbox keeps, and every line of his note points into it. Its
headings are Lem's only: the title, then one `## NAME` for each proposal (`names.name_of`), and
every text of a proposal or of the reviewer goes in as a quote, `> ` before each line. So the
proposal of a line is the nearest Lem heading at or above it (the plan of 2026-12-05, decision
10): a note on a heading is a note on its proposal, and a note on the title's lines is on none.

Above its first proposal, a file carries a line for each run of the record it tells that
proposed nothing, `The KIND's run at MOMENT proposed nothing`, and a retro's file the line of
builder decisions of each run it tells, `The count of the retro's run at MOMENT: builder decisions
the plan did not take: ...` (the plan of 2026-12-11, task 2; the plan of 2026-12-13,
`docs/plans/2026-12-13-periodic-review-one-message.md`, decision 5). The run's moment says which
run is told, so each one goes once; a file that holds such lines only names no proposal, and so
reads in the release before.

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
# The fixed words that open the retro's line of builder decisions in its run's read.
WORDS = "builder decisions the plan did not take:"
COUNTED = re.compile(rf"The count of the retro's run at (\S+): ({re.escape(WORDS)}.*)")
NOTHING = re.compile(r"The (?:night|retro)'s run at (\S+) proposed nothing\.?")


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


def line_of(read: str) -> str | None:
    """The line of builder decisions of a run's `read`: from the last of its fixed words to the
    end of their line; None for a read with no such line, as one of a run before it."""
    start = read.rfind(WORDS)
    if start < 0:
        return None
    return read[start:].partition("\n")[0].strip()


def counted_of(at: dt.datetime, line: str) -> str:
    """The told file's line that carries the line of builder decisions of the run at `at`."""
    return f"The count of the retro's run at {at.isoformat()}: {line}"


def counted_in(text: str) -> tuple[tuple[dt.datetime, str], ...]:
    """The moment of each run whose line of builder decisions a told file carries, with the
    line, in their order."""
    found = filter(None, map(COUNTED.fullmatch, text.splitlines()))
    return tuple(map(moment_and_line, found))


def nothing_of(kind: Kind, at: dt.datetime) -> str:
    """The told file's line that says the run of `kind` at `at` proposed nothing."""
    return f"The {kind}'s run at {at.isoformat()} proposed nothing"


def nothing_in(text: str) -> tuple[dt.datetime, ...]:
    """The moment of each run that a told file says proposed nothing, in their order."""
    found = filter(None, map(NOTHING.fullmatch, text.splitlines()))
    return tuple(dt.datetime.fromisoformat(one[1]) for one in found)


def moment_and_line(found: re.Match[str]) -> tuple[dt.datetime, str]:
    """The run's moment and the line of builder decisions of one matched line."""
    return dt.datetime.fromisoformat(found[1]), found[2]
