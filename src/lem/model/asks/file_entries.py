"""The entries of the owner's notes on one attached Markdown file in his Inbox reply, each with
its number, the lines of the file it marks, the words it marks and his words
(`file_notes.py` finds the file's part of the reply, `file_said.py` reads what an entry says).

Plannotator 0.29.18 writes each entry with `renderAnnotationEntries` of
`packages/ui/utils/parser.ts` (source at the tag `v0.29.18`), at the third level under the
file's heading: `### N. (line L) Feedback on: "WORDS"`, or `(lines L–M)`, or no lines for a note
on the whole file. Before the entries stands `I've reviewed this document and have N pieces of
feedback:`, and after them may stand `### Label Summary`; a part with images on the whole file
has `### Reference Images`. Any other line there is a form Lem does not read, and a fault that
names it, never a note read wrong.
"""

import re
from itertools import takewhile

from lem.model.asks.fenced_lines import Block, split, starts_of
from lem.model.asks.file_said import said, unread
from lem.records.base import Frozen

ENTRY = re.compile(r"### ([1-9]\d*)\. (?:\((?:line (\d+)|lines (\d+)–(\d+))\) )?(.*)")
OWN = re.compile(r"I've reviewed this document and have \d+ pieces? of feedback:")
HEADING = "### "
SUMMARY = "### Label Summary"
IMAGES = "### Reference Images"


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


def kept(block: Block) -> bool:
    """Whether an entry of the file's part is a note: neither the reference images nor the
    label summary, which ends the notes."""
    return block[0].strip() not in {IMAGES, SUMMARY}


def blocks_of(lines: list[str]) -> list[Block]:
    """The entries of the file's part, each its heading and the lines under it; the label
    summary and the reference images left out, and a fault for a line before the first entry
    that is not Plannotator's own."""
    starts = starts_of(lines, HEADING)
    before = lines[: starts[0]] if starts else lines
    strange = next(filter(foreign, before), None)
    if strange is not None:
        raise unread(strange)
    every = split(lines, starts)
    notes = takewhile(lambda block: block[0].strip() != SUMMARY, every)
    return list(filter(kept, notes))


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
