"""One question block of an ask, read as Plannotator reads it (`plannotator inbox --help`,
"Asking the reviewer questions" and "Decision lines and picture choices", 0.29.17).

The first line of the block that is not a line of its own (`Replaces:`, `Stopped:`, `Holds up:`,
`Stakes:`, `Shows:`, `Why:`, `Reversible:`, `Recommended:`) and not a choice is its question.
Its choices are `model/asks/choices.py`'s. Of a block that is a line, the terminal says its marks,
its question, its options and its `Recommended:` line (`said_lines`), which the count of an ask's
words leaves out (`app/asks/checked.py`).
"""

import re

from lem.model.asks import choices
from lem.records.asks import Block
from lem.records.base import Frozen

OWN = re.compile(
    r"(?P<name>replaces|stopped|holds up|stakes|shows|why|reversible|recommended)\s*:"
    r"\s*(?P<said>.*)",
    re.IGNORECASE,
)
RECOMMENDED = "recommended"
# The first and last line of a block in the text as written.
type Span = tuple[int, int]


class Read(Frozen, frozen=True, kw_only=True):
    """One block as read: its number in the file, its kind, its question, its choices, the text
    of each `Recommended:` line, the names of its other lines of its own (`holds up`,
    `stopped`), whether a `:::` line closed it, and its first and last line in the text as
    written, numbered from 1 among the lines split at each line feed, as the owner's Inbox
    numbers them (`inbox_walk.py`): its opener, and its `:::` line or the text's last line."""

    number: int
    block: Block
    prompt: str | None
    choices: tuple[choices.Choice, ...]
    recommended: tuple[str, ...]
    own: tuple[str, ...]
    closed: bool
    first: int
    last: int


def words(line: str) -> bool:
    """Whether `line` is words at the block's own indent: no line of its own, no choice."""
    indented = line[:1].isspace()
    if indented or not line.strip() or OWN.match(line):
        return False
    return choices.choice_line(line) is None


def guess_or_option(line: str) -> bool:
    """Whether `line` of a block is its `Recommended:` line or one of its options."""
    own = OWN.match(line)
    if own is not None and own["name"].lower() == RECOMMENDED:
        return True
    return choices.choice_line(line) is not None


def said_lines(lines: list[str], block: Read) -> set[int]:
    """The places of the lines of the line's block `block` that the terminal says as its one
    line: its opener and its `:::` line, its prompt, its options and its `Recommended:` line.
    Every other line of the block is text the owner reads, and counts."""
    # The lines past the opener, which stands at `block.first - 1`, to the block's end.
    inside = range(block.first, block.last)
    said = {spot for spot in inside if guess_or_option(lines[spot])}
    said.add(block.first - 1)
    worded = [spot for spot in inside if words(lines[spot])]
    # Its prompt is its first line of words.
    said.update(worded[:1])
    if block.closed:
        said.add(block.last - 1)
    return said


def read_block(
    number: int, block: Block, lines: tuple[str, ...], *, closed: bool, span: Span
) -> Read:
    """The block of kind `block`, of `lines` between its opener and its end, whose first and
    last line in the text as written are `span`."""
    own = [found for found in map(OWN.match, lines) if found is not None]
    names = tuple(found["name"].lower() for found in own)
    return Read(
        number=number,
        block=block,
        prompt=next((line.strip() for line in lines if words(line)), None),
        choices=choices.choices_of(lines),
        recommended=tuple(
            found["said"].strip()
            for found in own
            if found["name"].lower() == RECOMMENDED
        ),
        own=names,
        closed=closed,
        first=span[0],
        last=span[1],
    )


def named(block: Read) -> str:
    """How a fault names the block: its number and its question."""
    prompt = block.prompt or "no question"
    return f"block {block.number} ({prompt})"
