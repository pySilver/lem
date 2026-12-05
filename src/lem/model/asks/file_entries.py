"""The entries of the owner's notes on one attached Markdown file in his Inbox reply, each with
its number, the lines of the file it marks, the words it marks and his words
(`file_notes.py` finds the file's part of the reply, `file_said.py` reads what an entry says).

Plannotator 0.29.18 writes each entry with `renderAnnotationEntries` of
`packages/ui/utils/parser.ts` (source at the tag `v0.29.18`), at the third level under the
file's heading: `### N. (line L) Feedback on: "WORDS"`, or `(lines L–M)`, or no lines for a note
on the whole file. Before the entries stands `I've reviewed this document and have N pieces of
feedback:`, and after them may stand `### Label Summary`. Which `### ` lines are those, and which
are his words, `file_form.py` tells by their form. Any other line before the first entry is a
form Lem does not read, and a fault that names it, never a note read wrong; so is a part that
opens with pictures or answers, which the Inbox does not write on a file Lem sends.
"""

import re

from lem.model.asks.fenced_lines import Block, split
from lem.model.asks.file_form import OWN, summary_at
from lem.model.asks.file_numbers import counted, entry_starts
from lem.model.asks.file_said import said, unread
from lem.records.base import Frozen

ENTRY = re.compile(r"### ([1-9]\d*)\. (?:\((?:line (\d+)|lines (\d+)–(\d+))\) )?(.*)")


class FileNote(Frozen, frozen=True, kw_only=True):
    """One note of the owner on the file: its number in the file's part of his reply, the
    first and last line of the file it marks (None for a note on the whole file), the words it
    marks, and his words."""

    number: int
    first: int | None
    last: int | None
    words: str
    text: str


def foreign(line: str) -> bool:
    """Whether a line before the first entry is neither blank nor Plannotator's own."""
    words = line.strip()
    return bool(words) and not OWN.fullmatch(words)


def blocks_of(lines: list[str]) -> list[Block]:
    """The entries of the file's part, each its heading and the lines under it, up to the label
    summary; a fault for a line before the first entry that is not Plannotator's own, and for
    entries that do not add up to the part's count."""
    notes = lines[: summary_at(lines)]
    starts = entry_starts(notes)
    before = notes[: starts[0]] if starts else notes
    strange = next(filter(foreign, before), None)
    if strange is not None:
        raise unread(strange)
    counted(notes, starts)
    return split(notes, starts)


def entries_of(lines: list[str]) -> tuple[FileNote, ...]:
    """Each note of the file's part `lines`, the lines under its `## ` heading."""
    return tuple(note_of(heading, under) for heading, under in blocks_of(lines))


def lines_of(found: re.Match[str]) -> tuple[int | None, int | None]:
    """The first and last line an entry's heading names, None for neither."""
    one = found[2] or found[3]
    if not one:
        return None, None
    return int(one), int(found[4] or one)


def note_of(heading: str, under: list[str]) -> FileNote:
    """The note of one entry: its heading and the lines under it."""
    found = ENTRY.fullmatch(heading.rstrip())
    if found is None:
        raise unread(heading)
    first, last = lines_of(found)
    words, text = said(found[5], under, heading)
    return FileNote(
        number=int(found[1]), first=first, last=last, words=words, text=text
    )
