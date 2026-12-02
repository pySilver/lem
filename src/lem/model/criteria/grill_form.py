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
has one `place:` (a path and its line) and one `means:`, each on one line. An answer with no
obstacle says so in one line, `no obstacle`, so that an empty or a cut answer is never read as
"no obstacle found". `view:` lines are five at most. Any other line is refused: a `means` that
runs onto a second line is one.
"""

import re

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.criteria import grill_rows
from lem.records.base import Frozen
from lem.records.grilling import Obstacle

AT = re.compile(r"`?([^`\s]+:\d+(?:-\d+)?)`?")
TARGETS = re.compile(r"\s*(?:,|\band\b)\s*", re.IGNORECASE)
LOAD = "load"
# How many lines the short view has at most (the owner's answer Q2 of 2026-12-02: "a short view
# of how it can be built"; the five is the brief's of step 4b).
MOST = 5


class Found(Frozen, frozen=True, kw_only=True):
    """What one agent's answer names: its obstacles, and its short view."""

    obstacles: tuple[Obstacle, ...] = ()
    view: tuple[str, ...] = ()


def fits(word: str, criteria: int) -> bool:
    """Whether a word of an `obstacle:` line names the load, or one of the `criteria`."""
    if word == LOAD:
        return True
    return word.isdigit() and 1 <= int(word) <= criteria


def touched(row: grill_rows.Row, criteria: int) -> Obstacle:
    """The obstacle of an `obstacle:` line, with the criteria and the load it names and no
    place or means yet; refused for a word that is neither, or a number that is no criterion
    of the `criteria` grilled."""
    words = list(filter(None, TARGETS.split(row.said.lower())))
    if not words or not all(fits(word, criteria) for word in words):
        raise Refusal(
            grill_rows.CODE,
            f"line {row.number}: an obstacle names the numbers of the criteria it touches "
            f"(1 to {criteria}) or load, and {row.said!r} does not",
            grill_rows.FIX,
        )
    numbers = tuple(int(word) for word in words if word.isdigit())
    return Obstacle(criteria=numbers, load=LOAD in words, place="", means="")


def obstacle_of(block: tuple[grill_rows.Row, ...], criteria: int) -> Obstacle | None:
    """The obstacle of one block: what it touches, its one place and its one means; None for
    the rows before the first obstacle, which hold no place and no means."""
    if block[0].key != grill_rows.OBSTACLE:
        refusal = grill_rows.early(block)
        if refusal is not None:
            raise refusal
        return None
    places = grill_rows.said_by(block, grill_rows.PLACE)
    means = grill_rows.said_by(block, grill_rows.MEANS)
    at = AT.fullmatch(" ".join(places))
    if at is None or len(means) != 1:
        raise Refusal(
            grill_rows.CODE,
            f"the obstacle of line {block[0].number} needs one place: as path:line and "
            "one means:, each on one line",
            grill_rows.FIX,
        )
    found = touched(block[0], criteria)
    return replace(found, place=at[1], means=means[0])


def found_of(text: str, criteria: int) -> Found:
    """The obstacles and the short view of an answer to the grilling of `criteria` criteria;
    refused when a part is missing, or when it names neither an obstacle nor `no obstacle`."""
    rows = grill_rows.rows_of(text)
    blocks = grill_rows.blocks_of(rows)
    obstacles = tuple(filter(None, (obstacle_of(block, criteria) for block in blocks)))
    view = tuple(grill_rows.said_by(rows, grill_rows.VIEW))
    said_none = bool(grill_rows.said_by(rows, grill_rows.NONE))
    if said_none == bool(obstacles) or len(view) > MOST:
        raise Refusal(
            grill_rows.CODE,
            "an answer names its obstacles or says no obstacle, not both and not neither, "
            f"and its view has {MOST} lines at most",
            grill_rows.FIX,
        )
    return Found(obstacles=obstacles, view=view)
