"""One question block of an ask, read as Plannotator reads it (`plannotator inbox --help`,
"Asking the reviewer questions" and "Decision lines and picture choices", 0.29.17).

The first line of the block that is not a line of its own (`Replaces:`, `Stopped:`, `Holds up:`,
`Stakes:`, `Shows:`, `Why:`, `Reversible:`, `Recommended:`) and not a choice is its question.
Its choices are `model/asks/choices.py`'s.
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


class Read(Frozen, frozen=True, kw_only=True):
    """One block as read: its number in the file, its kind, its question, its choices, the text
    of each `Recommended:` line, the names of its other lines of its own (`holds up`,
    `stopped`), and whether a `:::` line closed it."""

    number: int
    block: Block
    prompt: str | None
    choices: tuple[choices.Choice, ...]
    recommended: tuple[str, ...]
    own: tuple[str, ...]
    closed: bool


def words(line: str) -> bool:
    """Whether `line` is words at the block's own indent: no line of its own, no choice."""
    indented = line[:1].isspace()
    if indented or not line.strip() or OWN.match(line):
        return False
    return choices.choice_line(line) is None


def read_block(
    number: int, block: Block, lines: tuple[str, ...], *, closed: bool
) -> Read:
    """The block of kind `block`, of `lines` between its opener and its end."""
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
    )
