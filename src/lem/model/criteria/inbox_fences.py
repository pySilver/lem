"""The check that the criteria stand in the owner's Inbox with no code fence left open: the
criteria's Markdown stands in the message under Lem's own question and above the cards and the
closed folds, and a fence that never closes runs to the end of the message, so all of it after
the fence reads as code. The same check holds other texts the criteria's ask or a plan's
message shows: the cards, the folds of `directions.md` and `criteria-read.md`, a plan's summary.

It walks the lines as Plannotator 0.29.17 reads a message (`walkTopLevelLines` of
`packages/core/question-block.ts`, read in the strings of its binary on 2026-12-03), which is not
CommonMark and not Lem's own reader (`fences.py`, which the landing and the readers of the plan
keep):

- the spaces of a line are those JavaScript's `trim()` takes, a byte order mark too;
- a line whose text after any spaces starts with three backticks opens a fence, at any indent and
  with any text after them, and the first later line of spaces then at least as many backticks
  closes it, with any text after them; a `~~~` line is no fence;
- display math, a line whose text after any spaces starts with `$$` or with a backslash and `[`,
  closes on the same line or on a later one before a blank line, and what follows its close on
  that line is read again as a line of its own; math with no close before a blank line is no
  math;
- a line whose text after any spaces starts with `:::` is a line like any other, since the message
  changes it so that it opens no block (`model/criteria/unblocked.py`); but a block named in the
  text after a math close is no such line, and it would run over Lem's own closing `:::`.

It does not model an HTML block, which Plannotator passes over (`htmlBlockEndAt`) before it looks
for a fence: next to a `<section>` or a `<details>` block, this walk and the Inbox can read a fence
differently, in both directions.

The text ends where the criteria end: the message puts a blank line after them, which closes no
fence and ends any math.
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
