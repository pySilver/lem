"""An ask's Markdown read into the parts Lem checks: its first heading, its question blocks, and
what in it draws (a picture, a drawn fence, a table), with the lines of a case and of the agreed
outcome that a question past the owner's yes needs.

A line inside a code fence is code: it opens no block and counts as no part; a fence that never
closes is refused (`model/criteria/fences.py`). The Inbox reads fences and blocks by rules of its
own, so the parts also hold what the Inbox reads (`inbox_walk.py`), and each of Lem's blocks
its first and last line in the text as written, numbered as the Inbox numbers them, which the
check of an ask compares (`inbox_blocks.py`).
"""

import re
from functools import partial
from itertools import starmap
from operator import itemgetter
from typing import cast

from lem.model.asks import blocks, inbox_walk
from lem.model.criteria import fences
from lem.records.asks import Block
from lem.records.base import Frozen

HEADING = re.compile(r"# (?P<title>\S.*)")
OPENER = re.compile(r":::(?P<block>question(?:-multi|-text)?)\s*")
END = ":::"
PICTURE = re.compile(
    r"!\[[^\]]*\]\((?P<path>[^)\s]+)[^)]*\)|<img\s[^>]*src=\"(?P<src>[^\"]+)\""
)
TABLE_RULE = re.compile(r"\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)+\|?")
NUMBERED = re.compile(r"\s*\d+[.)]\s+\S.*")
AGREED = re.compile(r"agreed:\s*\S.*", re.IGNORECASE)


class Parsed(Frozen, frozen=True, kw_only=True):
    """An ask's parts: its first heading's words, its blocks, the blocks, fences and display
    math the owner's Inbox reads, the word of each code fence, the path of each picture,
    whether it holds a table, how many numbered lines it has, and whether it says the agreed
    outcome (`Agreed: ...`)."""

    heading: str | None
    blocks: tuple[blocks.Read, ...]
    inbox: tuple[inbox_walk.Part, ...]
    fences: tuple[str, ...]
    pictures: tuple[str, ...]
    table: bool
    numbered: int
    agreed: bool


def heading_of(lines: list[str]) -> str | None:
    """The words of the first heading, when the file's first line of words is one."""
    first = next((line for line in lines if line.strip()), "")
    found = HEADING.fullmatch(first.rstrip())
    return None if found is None else found["title"].strip()


# A line of the text outside a code fence: its number in the text as written, and its words.
type Numbered = inbox_walk.Numbered
# The words of a numbered line.
WORDS = itemgetter(1)
# A block that opened: its kind, and the place of its opener's line among the lines read.
type Opened = tuple[Block, int]


def opener(line: str, index: int) -> Opened | None:
    """The block the line at the place `index` opens, or None."""
    started = OPENER.fullmatch(line.rstrip())
    return None if started is None else (cast("Block", started["block"]), index)


def block_at(
    lines: list[Numbered], number: int, opened: Opened, end: int | None, last: int
) -> blocks.Read:
    """The block number `number` of the file, `opened`, which runs to the place `end` among
    `lines`, its `:::` line, or to the end of the text when `end` is None, since it never
    closed; `last` is the number of its last line in the text as written."""
    block, start = opened
    inside = tuple(map(WORDS, lines[start + 1 : end]))
    closed = end is not None
    span = (lines[start][0], last)
    return blocks.read_block(number, block, inside, closed=closed, span=span)


def blocks_of(lines: list[Numbered], final: int) -> tuple[blocks.Read, ...]:
    """Each question block of the lines outside a code fence, in order; `final` is the number
    of the text's last line."""
    ends: list[tuple[int, Opened, int | None, int]] = []
    opened: Opened | None = None
    for index, (number, line) in enumerate(lines):
        if opened is None:
            opened = opener(line, index)
        elif line.strip() == END:
            ends.append((len(ends) + 1, opened, index, number))
            opened = None
    if opened is not None:
        ends.append((len(ends) + 1, opened, None, final))
    return tuple(starmap(partial(block_at, lines), ends))


def pictures_of(lines: list[str]) -> tuple[str, ...]:
    """The path of each picture, `![ALT](PATH)` or `<img src="PATH">`."""
    return tuple(
        found["path"] or found["src"]
        for line in lines
        for found in PICTURE.finditer(line)
    )


def read(text: str, where: str) -> Parsed:
    """The parts of the ask `text`, the file `where`; refused when a code fence never
    closes."""
    lines = text.splitlines()
    inside = fences.fenced(lines, where)
    kept = inbox_walk.numbered(text, lambda index: index not in inside)
    plain = [line for _, line in kept]
    return Parsed(
        heading=heading_of(lines),
        blocks=blocks_of(kept, text.count("\n") + 1),
        inbox=inbox_walk.parts(text),
        fences=tuple(fence.word for fence in fences.fences(lines)),
        pictures=pictures_of(plain),
        table=any(TABLE_RULE.fullmatch(line.strip()) for line in plain),
        numbered=sum(1 for line in plain if NUMBERED.fullmatch(line)),
        agreed=any(AGREED.match(line.strip()) for line in plain),
    )
