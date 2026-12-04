"""An ask's Markdown read into the parts Lem checks: its first heading, its question blocks, and
what in it draws (a picture, a drawn fence, a table), with the lines of a case and of the agreed
outcome that a question past the owner's yes needs.

A line inside a code fence is code: it opens no block and counts as no part; a fence that never
closes is refused (`model/criteria/fences.py`). The Inbox reads fences and blocks by rules of its
own, so the parts also hold the lines where the Inbox opens a block (`inbox_blocks.py`), which
the check of an ask compares with Lem's blocks.
"""

import re
from typing import cast

from lem.model.asks import blocks, inbox_blocks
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
    """An ask's parts: its first heading's words, its blocks, the number of each line where
    the owner's Inbox opens a block, the word of each code fence, the path of each picture,
    whether it holds a table, how many numbered lines it has, and whether it says the agreed
    outcome (`Agreed: ...`)."""

    heading: str | None
    blocks: tuple[blocks.Read, ...]
    inbox: tuple[int, ...]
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


# A block that opened: its kind, and the number of its opener's line.
type Opened = tuple[Block, int]


def opener(line: str, index: int) -> Opened | None:
    """The block the line number `index` opens, or None."""
    started = OPENER.fullmatch(line.rstrip())
    return None if started is None else (cast("Block", started["block"]), index)


def block_at(lines: list[str], opened: Opened, end: int, number: int) -> blocks.Read:
    """The block `opened`, which runs to the line number `end`: its `:::` line, or the end of
    the text when it never closed."""
    block, start = opened
    inside = tuple(lines[start + 1 : end])
    return blocks.read_block(number, block, inside, closed=end < len(lines))


def blocks_of(lines: list[str]) -> tuple[blocks.Read, ...]:
    """Each question block of the lines outside a code fence, in order."""
    found: list[blocks.Read] = []
    opened: Opened | None = None
    for index, line in enumerate(lines):
        if opened is None:
            opened = opener(line, index)
        elif line.strip() == END:
            found.append(block_at(lines, opened, index, len(found) + 1))
            opened = None
    if opened is not None:
        number = len(found) + 1
        found.append(block_at(lines, opened, len(lines), number))
    return tuple(found)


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
    plain = [line for number, line in enumerate(lines) if number not in inside]
    return Parsed(
        heading=heading_of(lines),
        blocks=blocks_of(plain),
        inbox=inbox_blocks.openers(text),
        fences=tuple(fence.word for fence in fences.fences(lines)),
        pictures=pictures_of(plain),
        table=any(TABLE_RULE.fullmatch(line.strip()) for line in plain),
        numbered=sum(1 for line in plain if NUMBERED.fullmatch(line)),
        agreed=any(AGREED.match(line.strip()) for line in plain),
    )
