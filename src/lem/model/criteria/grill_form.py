"""The form of a grilling agent's answer (`skills/lem/prompts/grilling.md`), read into its
obstacles and its short view, or refused with the line that does not hold it.

    obstacle: 2
    place: src/export/rows.py:88
    means: The export reads 1,000 rows at a time, so the 50,000 rows of criterion 2 take 50 reads.

    obstacle: 1, load
    place: src/export/rows.py:40
    means: ...

    view: A column writer beside `write_row`, fed by the note of each order.

Each obstacle opens with `obstacle:` and the numbers of the criteria it touches, or `load`, and
has one `place:` (a path, which may hold spaces, and its line) and one `means:`, each on one
line. An answer with no obstacle says so in one line, `no obstacle`, so that an empty or a cut
answer is never read as "no obstacle found". `view:` lines are five at most. Any other line is
refused: a `means` that runs onto a second line is one. What the form keeps is the agent's text,
which the page at the Mac and the pull request show as literal text (`grill_block.py`), and the
owner's Inbox as Markdown, a place in a code span that Lem writes, so that a place keeps no
backtick of its own.
"""

import re
from functools import partial

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.criteria import grill_rows
from lem.records.base import Frozen
from lem.records.grilling import Obstacle

CODE = grill_rows.CODE
FIX = grill_rows.FIX
AT = re.compile(r"`?([^`]+?:\d+(?:-\d+)?)`?")
TARGETS = re.compile(r"\s*(?:,|\band\b)\s*", re.IGNORECASE)
LOAD = "load"
# How many lines the short view has at most (the owner's answer Q2 of 2026-12-02: "a short view
# of how it can be built"; the five is the brief's of step 4b).
MOST = 5


class Found(Frozen, frozen=True, kw_only=True):
    """What one agent's answer names: its obstacles, and its short view."""

    obstacles: tuple[Obstacle, ...] = ()
    view: tuple[str, ...] = ()


def touched(row: grill_rows.Row, criteria: int) -> Obstacle:
    """The obstacle of an `obstacle:` line, with the criteria and the load it names and no
    place or means yet; refused for a word that is neither, or a number that is no criterion
    of the `criteria` grilled."""
    words = list(filter(None, TARGETS.split(row.said.lower())))
    numbers = tuple(int(word) for word in words if word.isdigit())
    named = len(numbers) + (LOAD in words) == len(words)
    known = all(1 <= one <= criteria for one in numbers)
    if not words or not named or not known:
        raise Refusal(
            CODE,
            f"line {row.number}: an obstacle names the numbers of the criteria it touches "
            f"(1 to {criteria}) or load, and {row.said!r} does not",
            FIX,
        )
    return Obstacle(criteria=numbers, load=LOAD in words, place="", means="")


def place_of(places: list[str]) -> str | None:
    """The one place of an obstacle, a path and its line, or None when it has none, more
    than one, or one with no line."""
    at = AT.fullmatch("`".join(places))
    return at[1].strip() if at else None


def obstacle_of(block: tuple[grill_rows.Row, ...], criteria: int) -> Obstacle | None:
    """The obstacle of one block: what it touches, its one place and its one means; None for
    the rows before the first obstacle, which hold no place and no means."""
    head = block[0]
    places = grill_rows.said_by(block, grill_rows.PLACE)
    means = grill_rows.said_by(block, grill_rows.MEANS)
    place = place_of(places)
    opened = head.key == grill_rows.OBSTACLE
    if not opened and not places + means:
        return None
    if not opened or place is None or len(means) != 1:
        raise Refusal(
            CODE,
            f"the obstacle of line {head.number} needs its obstacle: line, then one place: "
            "as path:line and one means:, each on one line",
            FIX,
        )
    return replace(touched(head, criteria), place=place, means=means[0])


def found_of(text: str, criteria: int) -> Found:
    """The obstacles and the short view of an answer to the grilling of `criteria` criteria;
    refused when a part is missing, or when it names neither an obstacle nor `no obstacle`."""
    rows = grill_rows.rows_of(text)
    blocks = grill_rows.blocks_of(rows)
    obstacles = tuple(
        filter(None, map(partial(obstacle_of, criteria=criteria), blocks))
    )
    view = tuple(grill_rows.said_by(rows, grill_rows.VIEW))
    said_none = bool(grill_rows.said_by(rows, grill_rows.NONE))
    if said_none == bool(obstacles) or len(view) > MOST:
        raise Refusal(
            CODE,
            "an answer names its obstacles or says no obstacle, not both and not neither, "
            f"and its view has {MOST} lines at most",
            FIX,
        )
    return Found(obstacles=obstacles, view=view)
