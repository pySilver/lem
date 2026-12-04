"""The check that the owner's Inbox reads each question block of an ask from the same first line
to the same last line as Lem does: the Inbox draws a question from the lines of its block and
gives one key for each block, and Lem binds the keys to its own questions in their order
(`model/asks/made.py`, `received`). A block that ends early for the Inbox shows the owner a text
box in place of its options, and a block that another block runs over is no question there.

The Inbox's lines are those `inbox_walk.py` walks, Plannotator 0.29.18's read, and Lem's are
those of its own blocks in the text as written (`reading.py`). So a `:::` line in a fence inside
a question block, which ends the question there for the Inbox; a `:::note` with no `:::` of its
own, or one after display math (`$$x$$ :::note`), which runs over the question after it; a sample
of a block in a `~~~` fence, and a block's line with spaces before it, which the Inbox opens and
Lem does not, are each a fault that names the line. `lem ask put` refuses it before it records
the ask (`checks.py`), and each send refuses it before the Inbox gets the text
(`app/asks/send.py`).
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.model.asks import blocks
from lem.model.asks.inbox_walk import FENCE, MATH

if TYPE_CHECKING:
    from lem.model.asks.inbox_walk import Part

# What the Inbox reads, and Lem's blocks.
type Parts = tuple[Part, ...]
type Blocks = tuple[blocks.Read, ...]

QUESTIONS = frozenset(("question", "question-multi", "question-text"))
# What each part the Inbox passes over is called, and what a block is.
CALLED = MappingProxyType({FENCE: "a code fence", MATH: "display math"})
A_BLOCK = "a block"
# What the Inbox does with the lines of a block, and the fix, after the blocks that differ.
RULE = (
    "The Inbox ends a question block at its first line that is `:::` alone, also inside a code "
    "fence, and opens a block at each line that is `:::NAME` alone, at any indent and inside a "
    "`~~~` fence too. Keep every `:::` line out of a question block, also inside a fence; end "
    "each other block, such as `:::note`, with a `:::` line of its own; write each block's first "
    "line as `:::question`, `:::question-multi` or `:::question-text` at its first column; and "
    "put a sample of a block in a fence of backticks outside every question block"
)


def fault(found: Parts, own: Blocks) -> str | None:
    """What an ask lacks when the Inbox reads the parts `found` and Lem the blocks `own`: each
    question block from the same first line to the same last line for both; None when they
    agree."""
    said = differences(found, own)
    if not said:
        return None
    listed = "; ".join(said)
    return (
        f"the same question blocks for the owner's Inbox as for Lem: {listed}. {RULE}"
    )


def differences(found: Parts, own: Blocks) -> list[str]:
    """Each block whose lines the Inbox and Lem read otherwise, in the order of its first line."""
    inbox = {part.first: part for part in found if part.kind in QUESTIONS}
    said = {block.first: differs(block, inbox, found) for block in own}
    for first in inbox.keys() - said.keys():
        said[first] = opened_more(inbox[first])
    return [text for _, text in sorted(said.items()) if text]


def differs(block: blocks.Read, inbox: dict[int, Part], found: Parts) -> str | None:
    """How the Inbox reads Lem's block `block` otherwise, when `inbox` holds its question blocks
    by their first lines, or None when the Inbox reads it the same."""
    name = blocks.named(block)
    part = inbox.get(block.first)
    if part is None:
        return not_opened(name, block, found)
    if part.last == block.last:
        return None
    if part.closed:
        inbox_end = f"ends {name} at the `:::` of line {part.last}"
    else:
        inbox_end = f"reads {name} to the end of the text"
    lem_end = f"at line {block.last}" if block.closed else "at the end of the text"
    return f"the Inbox {inbox_end}, where Lem ends it {lem_end}"


def not_opened(name: str, block: blocks.Read, found: Parts) -> str:
    """How the Inbox reads the first line of Lem's block `block`, named `name`, where it opens
    no question block."""
    covering = next(
        (part for part in found if part.first < block.first <= part.last), None
    )
    if covering is None:
        return f"the Inbox opens no question block at line {block.first}, where Lem opens {name}"
    what = CALLED.get(covering.kind, A_BLOCK)
    return (
        f"the Inbox reads line {block.first}, where Lem opens {name}, inside {what} that "
        f"line {covering.first} ({covering.head}) opens and that runs to line {covering.last}"
    )


def opened_more(part: Part) -> str:
    """The question block `part` of the Inbox, where Lem opens none."""
    return (
        f"the Inbox opens a question block at line {part.first} ({part.head}), where Lem "
        "opens none"
    )
