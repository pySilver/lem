"""The question blocks of an ask's Markdown as the owner's Inbox reads them, so that `lem ask put`
refuses an ask whose blocks Lem and the Inbox count differently: the Inbox gives one key for each
block it reads, and Lem binds the keys to its own questions in their order
(`model/asks/made.py`, `received`).

It walks the lines as Plannotator 0.29.17 reads a message (`walkTopLevelLines` of
`packages/core/question-block.ts`; `model/criteria/inbox_fences.py` says what that read is), which
is not Lem's own reader (`reading.py`, through `model/criteria/fences.py`):

- the spaces of a line are those JavaScript's `trim()` takes, a byte order mark too;
- a line whose text after any spaces starts with three backticks opens a fence, and the first
  later line of spaces then at least as many backticks closes it; a `~~~` line is no fence;
- display math (`$$`, or a backslash and `[`) is passed over to its close;
- a line whose text after any spaces starts with `:::question`, `:::question-multi` or
  `:::question-text` opens a block, at any indent, and a line of `:::` alone closes it.

So a `:::question` sample inside a `~~~` fence, which Lem reads as code, and a `:::question` line
with spaces before it, which Lem does not open, are each one block more for the Inbox than for
Lem.
"""

import re

from lem.model.criteria import inbox_fences

OPENER = re.compile(r":::question(?:-multi|-text)?(?![\w-])")
END = ":::"


def openers(text: str) -> tuple[int, ...]:
    """The number of each line of `text`, from 0, that opens a question block of the Inbox."""
    lines = text.split("\n")
    found: list[int] = []
    index = 0
    while index < len(lines):
        trimmed = inbox_fences.trim(lines[index])
        if OPENER.match(trimmed):
            found.append(index)
            index = block_end(lines, index)
        else:
            index = passed(lines, index, trimmed)
        index += 1
    return tuple(found)


def passed(lines: list[str], index: int, trimmed: str) -> int:
    """The last line of the fence or the math that line `index`, `trimmed`, opens, or `index`
    when it opens neither."""
    if trimmed.startswith(inbox_fences.FENCE):
        return fence_end(lines, index, trimmed)
    closed = inbox_fences.math_close(lines, index, trimmed)
    return index if closed is None else closed[0]


def fence_end(lines: list[str], index: int, trimmed: str) -> int:
    """The line that closes the fence `trimmed` opens at line `index`, or the last line when
    none does."""
    count = len(trimmed) - len(trimmed.lstrip(inbox_fences.TICK))
    ticks = inbox_fences.TICK * count
    start = index + 1
    return next(
        (
            later
            for later, line in enumerate(lines[start:], start=start)
            if inbox_fences.trim(line).startswith(ticks)
        ),
        len(lines) - 1,
    )


def block_end(lines: list[str], index: int) -> int:
    """The `:::` line that closes the block opened at line `index`, past each fence inside it,
    or the last line when none does."""
    later = index + 1
    while later < len(lines):
        trimmed = inbox_fences.trim(lines[later])
        if trimmed == END:
            return later
        if trimmed.startswith(inbox_fences.FENCE):
            later = fence_end(lines, later, trimmed)
        later += 1
    return len(lines) - 1


def fault(opened: tuple[int, ...], blocks: int) -> str | None:
    """What an ask lacks when the Inbox opens a block at each line of `opened` and Lem reads
    `blocks` blocks: the same blocks for both; None when they agree."""
    if len(opened) == blocks:
        return None
    numbers = [str(index + 1) for index in opened]
    lines = ", ".join(numbers) or "none"
    return (
        f"the same question blocks for the owner's Inbox: it opens {len(opened)} "
        f"(lines {lines}) where Lem reads {blocks}, so his answers there would bind to the "
        "wrong questions. The Inbox opens a block at a `:::question` line with spaces before "
        "it and inside a `~~~` fence: start each block's line at its first column, and put a "
        "sample of a block in a fence of backticks"
    )
