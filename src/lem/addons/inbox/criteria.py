"""The criteria that wait for the owner's yes, above their question in the task's Inbox thread:
the text of `criteria.md` in the task's folder as the task's session wrote it, so that he says yes
to what he reads (the fast track's one criterion with its case, or the standard track's set).

A text of more than MAX_LINES lines shows its first MAX_LINES with a line that gives the count, and
the message attaches the whole file. A text with a line that the Inbox reads as the start or the
end of a block of its own (`:::`) goes inside a code fence, longer than any run of backticks in
it, so that no line of the criteria becomes a question of the thread.
"""

import re

from lem.app.criteria.where import NAME
from lem.records.base import Frozen

# How many lines of the criteria the question shows (the lead's choice: a set of five criteria
# with their cases and tests is about 40 lines; an unmeasured estimate).
MAX_LINES = 60
# A line the Inbox reads as the edge of a block of its own.
BLOCK = re.compile(r"^\s*:::", re.MULTILINE)
TICKS = re.compile(r"`+")
FENCE_MIN = 3


class Shown(Frozen, frozen=True, kw_only=True):
    """The criteria as the question shows them, and the file the message attaches when they
    are cut."""

    text: str
    attach: str | None = None


def shown(text: str, path: str) -> Shown:
    """The criteria of `text`, read from `path`, as the question shows them."""
    lines = text.splitlines()
    cut = len(lines) > MAX_LINES
    kept = "\n".join(lines[:MAX_LINES]) if cut else text
    block = fenced(kept) if BLOCK.search(kept) else kept
    if not cut:
        return Shown(text=block)
    told = f"The first {MAX_LINES} of its {len(lines)} lines; the whole {NAME} is attached."
    return Shown(text=f"{block}\n\n{told}", attach=path)


def fenced(text: str) -> str:
    """`text` in a code fence longer than its longest run of backticks."""
    runs = TICKS.findall(text)
    longest = max(map(len, runs), default=0)
    fence = "`" * max(FENCE_MIN, longest + 1)
    return f"{fence}markdown\n{text}\n{fence}"
