"""The lines of an ask's Markdown as the owner's Inbox walks them: each block it opens, of any
name, and each fence and display math it passes over, with its first and last line, numbered from
1 among the lines split at each line feed. `inbox_blocks.py` compares its question blocks with
Lem's own.

It walks as Plannotator 0.29.18 reads a message (`walkTopLevelLines` of
`packages/core/question-block.ts`, with `codeFenceCloseIndex`, `scanDisplayMath`,
`DIRECTIVE_OPEN_RE` and `directiveCloseIndex` of `packages/core/markdown-structure.ts`, read at
its commit `8c711002b` on 2026-12-04), which is not Lem's own reader (`reading.py`, through
`model/criteria/fences.py`):

- the lines are split at each line feed, and the spaces of a line are those JavaScript's `trim()`
  takes, a byte order mark too;
- outside a block, a line whose text after any spaces starts with three backticks opens a fence,
  and the first later line of spaces then at least as many backticks closes it; a `~~~` line is
  no fence;
- outside a block, display math (`$$`, or a backslash and `[`) is passed over to its close, and
  the text after a close inside a line is read again as a line of its own: `$$x$$ :::note` opens
  a block;
- a line that is `:::NAME` alone after its spaces opens a block of that name, any name, at any
  indent, `:::note` and `::: Question` too;
- a block ends at its first later line that is `:::` alone, also inside a fence: blocks do not
  nest, and no fence is read inside one.

It does not model an HTML block, which Plannotator passes over before it looks for a fence
(`model/criteria/inbox_fences.py` says the same), nor front matter, which an ask cannot start with:
its first line is its heading (`checks.py`).
"""

import re
from itertools import accumulate
from typing import TYPE_CHECKING

from lem.model.criteria import inbox_fences
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Callable

DIRECTIVE = re.compile(r":::\s*(?P<name>[a-zA-Z][a-zA-Z0-9-]*)\s*")
END = ":::"
FENCE = "fence"
MATH = "math"


class Part(Frozen, frozen=True, kw_only=True):
    """A part the Inbox reads over its lines: a block, by its name in lower case, or a fence or
    display math that it passes over; its first and last line, numbered from 1, whether a line
    closed it, and the text it opens with, trimmed."""

    kind: str
    first: int
    last: int
    closed: bool
    head: str


# The part a line opens, or None, and the place of the next line to read, from 0.
type Step = tuple[Part | None, int]
# A line of the text: its number among the lines split at each line feed, and its words.
type Numbered = tuple[int, str]


def parts(text: str) -> tuple[Part, ...]:
    """Each block, fence and display math of `text` that the Inbox reads outside a block, in
    order."""
    lines = text.split("\n")
    found: list[Part] = []
    index = 0
    while index < len(lines):
        part, index = step(lines, index)
        if part is not None:
            found.append(part)
    return tuple(found)


def step(lines: list[str], index: int) -> Step:
    """The part the line at the place `index` of `lines` opens, or None, and the next line to
    read."""
    head = inbox_fences.trim(lines[index])
    if head.startswith(inbox_fences.FENCE):
        ticks = head.removesuffix(head.lstrip(inbox_fences.TICK))
        end = first_line(lines, index, lambda line: line.startswith(ticks))
        return spanned(FENCE, head, index, end, len(lines))
    math = inbox_fences.math_close(lines, index, head)
    if math is not None:
        return math_step(lines, index, math, head)
    opened = DIRECTIVE.fullmatch(head)
    if opened is None:
        return None, index + 1
    end = first_line(lines, index, lambda line: line == END)
    return spanned(opened["name"].lower(), head, index, end, len(lines))


def spanned(kind: str, head: str, index: int, end: int, count: int) -> Step:
    """The part `kind` that `head` opens at the place `index` and the place `end` closes, or
    that runs to the last of the `count` lines when `end` is `count`; and the next line to
    read."""
    first = index + 1
    last = min(end + 1, count)
    closed = end < count
    part = Part(kind=kind, first=first, last=last, closed=closed, head=head)
    return part, last


def math_step(
    lines: list[str], index: int, math: inbox_fences.Closed, head: str
) -> Step:
    """The display math `head` opens at the place `index` and that closes as `math` says. The
    text after its close inside a line takes that line's place in `lines`, to be read again."""
    end, rest = math
    part, after = spanned(MATH, head, index, end, len(lines))
    if not rest:
        return part, after
    lines[end] = rest
    return part, end


def first_line(lines: list[str], index: int, closes: Callable[[str], bool]) -> int:
    """The place of the first line after the place `index` that `closes` takes, trimmed, or the
    number of lines when none does."""
    start = index + 1
    return next(
        (
            later
            for later, line in enumerate(lines[start:], start=start)
            if closes(inbox_fences.trim(line))
        ),
        len(lines),
    )


def numbered(text: str, outside: Callable[[int], bool]) -> list[Numbered]:
    """Each line of `text` as `splitlines` gives it whose place, from 0, `outside` takes, with
    its number among the lines split at each line feed, from 1, as the Inbox numbers them: a
    line that a carriage return or a line separator alone ends shares its number with the next
    one."""
    feeds = (line.count("\n") for line in text.splitlines(keepends=True))
    numbers = accumulate(feeds, initial=1)
    pairs = zip(numbers, text.splitlines(), strict=False)
    return [pair for index, pair in enumerate(pairs) if outside(index)]
