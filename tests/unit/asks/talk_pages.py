"""The criteria of a talk, asked as one page over the session, for the cases of his answer on
that page."""

from typing import TYPE_CHECKING

from unit.asks import world
from unit.criteria.world import FULL

if TYPE_CHECKING:
    from pathlib import Path

    from unit.asks.pages import Pages


def criteria_asked(checkout: Path, fake: Pages) -> Path:
    """The criteria of the standard track wait for his yes in a talk, asked as one page over
    the session: the path of `criteria.md`."""
    world.task(checkout, world.SLUG, hold=world.CRITERIA)
    path = world.folder_of(checkout) / "criteria.md"
    path.write_text(FULL, encoding="utf-8")
    world.put_criteria(checkout, world.SLUG, world.SESSION, fake)
    assert (world.ask_of(checkout).place, world.ask_of(checkout).kind) == (
        "session",
        "page",
    )
    return path
