"""A page over the session, for the cases of a page's end (criteria 2 and 7 of
`docs/plans/2026-12-05-one-question-one-place.md`, task 2): a talk's page as Lem 0.4.27 put it,
in the session (Lem puts a talk's page in the task's Inbox thread now, `model/asks/place.py`),
or the criteria of a talk, asked as one page over the session."""

from typing import TYPE_CHECKING

from unit.asks import world
from unit.criteria.world import FULL

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.asks import Ask
    from unit.asks.pages import Pages


def put(checkout: Path, fake: Pages, tmp_path: Path, text: str = world.TWO_ASK) -> Ask:
    """A talk's page of Lem 0.4.27: it waits in the session, and `fake` sent nothing."""
    ask = world.session_page(checkout, world.ask_file(tmp_path / "session", text))
    assert (ask.place, fake.messages) == ("session", [])
    return ask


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
