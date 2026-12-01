"""The criteria that wait for the owner's yes, above their question in the task's Inbox thread:
the text of `criteria.md` in the task's folder as the task's session wrote it, so that he says yes
to what he reads (the fast track's one criterion with its case, or the standard track's set).

The text always goes in one code fence, longer than any run of backticks in it, so that no line
of it is read as a block, a fence or a choice of the Inbox, and a cut leaves nothing open. A text
of more than MAX_LINES lines shows its first MAX_LINES, with a line that gives the count and says
where the whole text is: the message attaches no file, since the Inbox reads question blocks out
of an attached Markdown file.
"""

import re

from lem.app.criteria.where import NAME

# How many lines of the criteria the question shows (the lead's choice: a set of five criteria
# with their cases and tests is about 40 lines; an unmeasured estimate).
MAX_LINES = 60
TICKS = re.compile(r"`+")
FENCE_MIN = 3


def shown(text: str) -> str:
    """The criteria of `text` as the question shows them."""
    lines = text.splitlines()
    block = fenced("\n".join(lines[:MAX_LINES]))
    if len(lines) <= MAX_LINES:
        return block
    told = (
        f"The first {MAX_LINES} of its {len(lines)} lines: the whole text is on the task's "
        f"Criteria tab, and in {NAME} of the task's folder."
    )
    return f"{block}\n\n{told}"


def fenced(text: str) -> str:
    """`text` in a code fence longer than its longest run of backticks."""
    runs = TICKS.findall(text)
    longest = max(map(len, runs), default=0)
    fence = "`" * max(FENCE_MIN, longest + 1)
    return f"{fence}markdown\n{text}\n{fence}"
