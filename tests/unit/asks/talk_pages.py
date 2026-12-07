"""A talk's page, for the cases of a page's end (criteria 2 and 7 of
`docs/plans/2026-12-05-one-question-one-place.md`, task 2): the ask of a talk or its criteria
asked as one page over the session."""

from typing import TYPE_CHECKING

from unit.asks import world
from unit.criteria.world import FULL

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.asks import Ask
    from lem.records.task import Shape
    from unit.asks.pages import Pages


def put(checkout: Path, fake: Pages, tmp_path: Path, text: str = world.TWO_ASK) -> Ask:
    """The ask of a talk the session put: it waits in the session."""
    world.put_ask(checkout, fake, world.ask_file(tmp_path / "session", text))
    ask = world.ask_of(checkout)
    assert ask.place == "session"
    return ask


def criteria_asked(checkout: Path, fake: Pages, shape: Shape | None = None) -> Path:
    """The criteria of the standard track wait for his yes in a talk, asked as one page over
    the session: the path of `criteria.md`."""
    fields: dict[str, object] = {} if shape is None else {"shape": shape}
    world.task(checkout, world.SLUG, hold=world.CRITERIA, **fields)
    path = world.folder_of(checkout) / "criteria.md"
    path.write_text(FULL, encoding="utf-8")
    world.put_criteria(checkout, world.SLUG, world.SESSION, fake)
    assert (world.ask_of(checkout).place, world.ask_of(checkout).kind) == (
        "session",
        "page",
    )
    return path
