"""The check that the criteria stand in the owner's Inbox with no code fence left open: the
criteria's Markdown stands in the message under Lem's own question and above the cards and the
closed folds, and a fence that never closes runs to the end of the message, so all of it after
the fence reads as code. Follow `walkTopLevelLines` in `packages/core/question-block.ts`
(Plannotator 0.29.17 binary, read 2026-12-03). After JavaScript's trim, three or more backticks
open a fence and at least as many close it. Tildes do neither. Display math with no close
before a blank line is no math, and a blank line never closes a fence.

`model/criteria/unblocked.py` disarms `:::` at a line's start. After a math close on that line
it can still open a block that takes Lem's own close. This walk skips no HTML block, so near
`<section>` or `<details>` it can disagree with the Inbox either way.
"""

import re
from types import MappingProxyType

from lem.kernel.errors import Refusal

TICK = "`"
FENCE = TICK * 3
# The opener of display math, and its close.
MATH = MappingProxyType({"$$": "$$", r"\[": r"\]"})
SIDE = 2
# The spaces at the two ends of a line that JavaScript's `trim()` takes: a byte order mark too.
ENDS = re.compile(r"^[\s\ufeff]+|[\s\ufeff]+$")
OPEN_FENCE = "open-fence"
OPEN_BLOCK = "open-block"
BLOCK = re.compile(r":::\s*[a-zA-Z][a-zA-Z0-9-]*\s*")

# What each refusal says after the line it names, and its fix.
SAYS = MappingProxyType(
    {
        OPEN_FENCE: (
            (
                "opens a code block that never closes in the owner's Inbox, so each line after "
                "it reads as code there, Lem's question too. The Inbox closes a fence of "
                "backticks only with backticks, and reads a ~~~ line as no fence"
            ),
            (
                "close the fence with a line of as many backticks, or put a sample that holds "
                "fences of its own in a longer fence of backticks (```` around ```)"
            ),
        ),
        OPEN_BLOCK: (
            (
                "opens a block of the owner's Inbox after its math, and the block runs over "
                "Lem's question"
            ),
            "put the ::: text on a line of its own",
        ),
    }
)

type Closed = tuple[int, str]


def checked(text: str, where: str) -> None:
    """Refuse the criteria `text` of the file `where` when the owner's Inbox would read a code
    fence of it that never closes, or a block that opens after a math close."""
    lines = text.split("\n")
    index = 0
    while index < len(lines):
        index = read_on(lines, index, lines[index], where)


def read_on(lines: list[str], index: int, line: str, where: str) -> int:
    """Read `line`, line `index` of `lines` or the text after a math close on it, and give the
    number of the next line to read."""
    trimmed = trim(line)
    if trimmed.startswith(FENCE):
        return fence_close(lines, index, trimmed, where) + 1
    closed = math_close(lines, index, trimmed)
    if closed is None:
        return index + 1
    end, rest = closed
    if not rest:
        return end + 1
    if BLOCK.fullmatch(rest):
        raise refusal(OPEN_BLOCK, end, lines[end], where)
    return read_on(lines, end, rest, where)


def fence_close(lines: list[str], index: int, trimmed: str, where: str) -> int:
    """The number of the line that closes the fence `trimmed` opens at line `index`; a fence
    that never closes is refused."""
    ticks = TICK * (len(trimmed) - len(trimmed.lstrip(TICK)))
    start = index + 1
    for later, line in enumerate(lines[start:], start=start):
        if trim(line).startswith(ticks):
            return later
    raise refusal(OPEN_FENCE, index, lines[index], where)


def trim(line: str) -> str:
    """`line` with no spaces at its two ends, as Plannotator trims it."""
    return ENDS.sub("", line)


def math_close(lines: list[str], index: int, trimmed: str) -> Closed | None:
    """The line where the display math that `trimmed` opens at line `index` closes, and the
    text after its close; None when `trimmed` opens no math or it never closes before a blank
    line."""
    close = MATH.get(trimmed[:SIDE])
    if close is None:
        return None
    after = trimmed[SIDE:]
    inline = after.find(close)
    if inline >= 0:
        return index, trim(after[inline + SIDE :])
    return later_close(lines, index, close)


def later_close(lines: list[str], index: int, close: str) -> Closed | None:
    """The first line after line `index` that holds `close`, and the text after it; None when
    a blank line or the end of the text comes first."""
    start = index + 1
    for later, line in enumerate(lines[start:], start=start):
        if not trim(line):
            return None
        at = line.find(close)
        if at >= 0:
            return later, trim(line[at + SIDE :])
    return None


def refusal(code: str, index: int, line: str, where: str) -> Refusal:
    """The refusal `code` of line `index`, `line`, of the file `where`."""
    why, fix = SAYS[code]
    number = index + 1
    shown = trim(line)
    return Refusal(code, f"{where}: line {number} ({shown}) {why}", fix)
