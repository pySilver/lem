"""Which lines of a file's part of the owner's notes are Plannotator's entry headings, told by
their numbers (Plannotator 0.29.18: `exportLinkedDocAnnotations` and `renderAnnotationEntries` of
`packages/ui/utils/parser.ts`, at the tag `v0.29.18`).

The part's first line says how many notes it holds, each reply under an entry taken in; the
entries' headings `### N.` count up from 1 to that count less the replies. A `### ` line of his
with a number above the entries' is his words. A part whose entries do not count up so is a fault:
a heading of his with a number the entries use, or a reply's line of his, would make Lem read his
words as an entry, and Lem never guesses which is his.
"""

import re

from lem.kernel.errors import Fault
from lem.model.asks.fenced_lines import placed
from lem.model.asks.file_form import OWN

NUMBERED = re.compile(r"### ([1-9]\d*)\. ")
# A reply under an entry (`replyBlock`), indented by its depth.
REPLY = re.compile(r"\s*- \*\*Reply \(.+\):\*\* ")


def count_said(outer: list[str]) -> int:
    """The count of notes that the part's first line among `outer` says; 0 for a part with
    none."""
    said = (OWN.fullmatch(line.strip()) for line in outer)
    found = next(filter(None, said), None)
    return 0 if found is None else int(found[1])


def counts_of(lines: list[str]) -> tuple[int, int]:
    """The count of notes that a part's first line says, and the replies under its entries."""
    outer = [line for _, line in placed(lines)]
    replies = [line for line in outer if REPLY.match(line)]
    return count_said(outer), len(replies)


def number_of(line: str, count: int) -> int | None:
    """The number of an entry's heading `line` up to `count`; None for any other line."""
    found = NUMBERED.match(line)
    if found is None or int(found[1]) > count:
        return None
    return int(found[1])


def numbered(lines: list[str], count: int) -> dict[int, int]:
    """Each line of `lines` outside a fence that has an entry heading's form with a number up
    to `count`, by where it stands, with its number."""
    found = {index: number_of(line, count) for index, line in placed(lines)}
    return {index: number for index, number in found.items() if number is not None}


def entry_starts(lines: list[str]) -> list[int]:
    """Where each line of a part's notes `lines` stands that has an entry heading's form, with a
    number up to the count its first line says."""
    count, _ = counts_of(lines)
    return list(numbered(lines, count))


def counted(lines: list[str], starts: list[int]) -> None:
    """A fault when the entries at `starts` of a part's notes `lines` do not count up from 1 to
    the count its first line says, less the replies."""
    count, replies = counts_of(lines)
    numbers = [number_of(lines[index], count) for index in starts]
    if numbers != list(range(1, count - replies + 1)):
        raise Fault(
            f"the owner's reply holds notes on an attached file whose entries {numbers} and "
            f"{replies} replies do not add up to the {count} it says, so Lem cannot tell his "
            f"words from Plannotator's headings"
        )
