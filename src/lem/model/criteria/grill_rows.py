"""The lines of a grilling agent's answer (`grill_form.py`): each line that holds words as a row
of the form, its key and what it says, and the rows of each obstacle; any other line is refused
with its number.
"""

import re
from itertools import count, pairwise

from lem.kernel.errors import Refusal
from lem.records.base import Frozen

CODE = "grill-form"
FIX = (
    "an answer holds the form of skills/lem/prompts/grilling.md; when it does not, record "
    'the agent as failed: lem criteria grill SLUG failed --seat NAME --why "WHY"'
)
OBSTACLE = "obstacle"
PLACE = "place"
MEANS = "means"
PARTS = frozenset((PLACE, MEANS))
VIEW = "view"
NONE = "none"
KEYED = re.compile(r"(obstacle|place|means|view):\s*(\S.*)", re.IGNORECASE)
NO_OBSTACLE = re.compile(r"no obstacle\.?", re.IGNORECASE)
# How much of a line that is no line of the form a refusal shows.
SHOWN = 60


class Row(Frozen, frozen=True, kw_only=True):
    """One line of the answer that holds words: its number, its key and what it says."""

    number: int
    key: str
    said: str = ""


def row_of(number: int, line: str) -> Row | None:
    """The line `number` of the answer as a row of the form, None for a blank line; refused
    when it is none."""
    stripped = line.strip()
    if not stripped or NO_OBSTACLE.fullmatch(stripped):
        return Row(number=number, key=NONE) if stripped else None
    keyed = KEYED.fullmatch(stripped)
    if keyed is None:
        shown = stripped[:SHOWN]
        raise Refusal(
            CODE,
            f"line {number} of the answer, {shown!r}, is no line of the form: each line "
            "opens with obstacle:, place:, means: or view:, and a means is one line",
            FIX,
        )
    key, said = keyed.groups()
    return Row(number=number, key=key.lower(), said=said.strip())


def blocks_of(rows: tuple[Row, ...]) -> list[tuple[Row, ...]]:
    """The rows before the first obstacle, then the rows of each obstacle: its `obstacle:`
    line and the rows up to the next one."""
    heads = [index for index, row in enumerate(rows) if row.key == OBSTACLE]
    edges = sorted({0, *heads, len(rows)})
    return [rows[slice(*pair)] for pair in pairwise(edges)]


def rows_of(text: str) -> tuple[Row, ...]:
    """Each line of the answer `text` that holds words, as a row of the form."""
    rows = map(row_of, count(1), text.splitlines())
    return tuple(filter(None, rows))


def said_by(rows: tuple[Row, ...], key: str) -> list[str]:
    """What each row of `rows` with the key `key` says, in their order."""
    return [row.said for row in rows if row.key == key]


def early(block: tuple[Row, ...]) -> Refusal | None:
    """The refusal of a place or a means in the rows before the first obstacle, or None."""
    found = next((row for row in block if row.key in PARTS), None)
    if found is None:
        return None
    return Refusal(
        CODE, f"line {found.number}: a {found.key} comes before any obstacle", FIX
    )
