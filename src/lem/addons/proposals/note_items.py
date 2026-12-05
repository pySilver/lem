"""The owner's notes in a reviewer's item: its last part, `## The owner's notes`, one entry for
each note he put on a line of a told file (`told_files.py`), which the board's Backlog view shows
with the item's text and `lem proposals list` gives to the next retro.

Each entry starts with one line that names the note: its number in his reply and the reply's id,
the line and the told file it marks, the proposal of that line and the day Lem took it, and the
words it marks; his words follow as a quote. The reply's id with the note's place is its identity
(the plan of 2026-12-05, decision 14), so two notes of one reply on proposals that passed into one
item are both kept, and a note is written once. The release before reads the part as text of the
item (the board's `views/backlog/head.py`), and its other readers read only the item's head and
title.
"""

import datetime as dt
import re
from itertools import starmap
from typing import TYPE_CHECKING

from lem.addons.proposals import told_text
from lem.kernel.errors import Fault
from lem.model.asks.fenced_lines import split, starts_of
from lem.records.base import Day, Frozen

if TYPE_CHECKING:
    from lem.model.asks.file_entries import FileNote

HEADING = "## The owner's notes"
START = "- Note "
# The words a note marks, as its entry names them: at most this many characters.
SHOWN = 120
ENTRY = re.compile(
    r"- Note (?P<number>\d+) of the reply (?P<reply>\S+), line (?P<line>\d+) of "
    r"(?P<told>\S+), on (?P<proposal>(?:night|retro) of \d{4}-\d{2}-\d{2} #\d+), taken on "
    r"(?P<day>\d{4}-\d{2}-\d{2})(?:, on the words \"(?P<words>.*)\")?:"
)


class ItemNote(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """One of the owner's notes as an item keeps it: the proposal it is on, the day Lem took
    it, the reply it came in and its number there, the told file's name and its line, the
    words it marks, and his words."""

    proposal: str
    day: Day
    reply: str
    number: int
    told: str
    line: int
    words: str
    text: str


def identity(note: ItemNote) -> tuple[str, int, int]:
    """What names a note once: its reply, its number there, and its line."""
    return note.reply, note.number, note.line


def item_note(
    proposal: str, told: tuple[str, str], note: FileNote, day: dt.date
) -> ItemNote:
    """The note `note` of the reply and the told file of `told` on the proposal `proposal`,
    taken on `day`; only a note on a line is on a proposal."""
    reply, named = told
    if note.first is None:
        raise Fault(f"note {note.number} of the reply {reply} marks no line")
    words = " ".join(note.words.split())
    cut = words[: SHOWN - 1]
    shown = words if len(words) <= SHOWN else f"{cut}…"
    return ItemNote(
        proposal=proposal,
        day=day,
        reply=reply,
        number=note.number,
        told=named,
        line=note.first,
        words=shown,
        text=note.text,
    )


def entry_of(note: ItemNote) -> str:
    """The note's entry in the item: its line, then the owner's words quoted under it."""
    marks = f', on the words "{note.words}"' if note.words else ""
    which = f"- Note {note.number} of the reply {note.reply}"
    where = f"line {note.line} of {note.told}, on {note.proposal}"
    said = told_text.quoted(note.text or "(no words)")
    indented = "\n".join(f"  {line}" for line in said.splitlines())
    return f"{which}, {where}, taken on {note.day}{marks}:\n\n{indented}\n"


def notes_in(text: str) -> tuple[ItemNote, ...]:
    """The owner's notes the item `text` keeps, in their order."""
    lines = text.partition(f"\n{HEADING}\n")[2].splitlines()
    return tuple(starmap(note_at, split(lines, starts_of(lines, START))))


def note_at(head: str, under: list[str]) -> ItemNote:
    """The note of an entry: its line and the quoted lines under it."""
    found = ENTRY.fullmatch(head)
    if found is None:
        raise Fault(f"an entry of the owner's notes Lem did not write: {head!r}")
    quote = (line.strip().removeprefix(">").removeprefix(" ") for line in under)
    return ItemNote(
        proposal=found["proposal"],
        day=dt.date.fromisoformat(found["day"]),
        reply=found["reply"],
        number=int(found["number"]),
        told=found["told"],
        line=int(found["line"]),
        words=found["words"] or "",
        text="\n".join(quote).strip(),
    )


def with_note(text: str, note: ItemNote) -> str:
    """The item `text` with the note `note` at the end of its notes, the part made when it
    has none."""
    body = text.rstrip("\n")
    if f"\n{HEADING}\n" not in f"{body}\n":
        body = f"{body}\n\n{HEADING}"
    return f"{body}\n\n{entry_of(note)}"
