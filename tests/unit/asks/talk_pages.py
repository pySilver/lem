"""A talk's page and the owner's word over it, for the cases of a page's end (criteria 2, 6 and 7
of `docs/plans/2026-12-05-one-question-one-place.md`, task 2): the ask of a talk or its criteria
asked as one page over the session, his "go alone" or "busy" said in another session, and the
personas' read of the criteria."""

import os
from datetime import UTC, datetime
from functools import partial
from typing import TYPE_CHECKING

import msgspec

from lem.app.asks import criteria_put
from lem.app.criteria import persona
from lem.app.owner import busy
from lem.app.tasks import alone, alone_reach
from lem.board import workspaces
from lem.kernel import paths
from lem.model.criteria import digest, reads
from lem.model.criteria.read import sheet_of
from lem.model.task.alone_word import Said, Word
from lem.records.busy import Busy
from lem.records.decisions import Taken
from unit.asks import world
from unit.criteria.world import FULL
from unit.sessions.terminal import with_caller
from unit.sessions.world import here_of

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.records.asks import Ask
    from lem.records.record import Record
    from lem.records.task import Shape
    from unit.asks.pages import Pages

EIGHT = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)


def reach_of(checkout: Path, fake: Pages) -> alone_reach.Reach:
    """The reach of the owner's word, said in another session of his, with the page's fake as
    the Inbox and the page's program."""
    here = here_of(checkout, with_caller())
    return alone_reach.Reach(here=here, inbox=fake)


def worded(checkout: Path, fake: Pages, said: Said) -> Callable[[], object]:
    """The owner's "go alone" on the task, or his "busy" on the machine, said at eight in
    another session."""
    reach = reach_of(checkout, fake)
    if said == "busy":
        home = paths.home(os.environ)
        workspaces.changed(home, str(checkout), add=True)
        word = msgspec.convert(
            {"word": "busy", "at": EIGHT, "machine": "macbook"}, Busy
        )
        return partial(busy.busied, home, (checkout,), word, lambda _: reach)
    return partial(alone.said, reach, world.SLUG, Word(said=said, at=EIGHT))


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
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    assert (world.ask_of(checkout).place, world.ask_of(checkout).kind) == (
        "session",
        "page",
    )
    return path


def read_by_the_personas(checkout: Path, path: Path) -> None:
    """The personas' read of the criteria of `path`, ended with two answers."""
    found = sheet_of(path.read_text(encoding="utf-8"), path.name)
    persona.noted(
        checkout,
        world.SLUG,
        ("done", "lem"),
        reads.Found(
            asked=2,
            answered=2,
            families=("opus",),
            criteria=len(found.criteria),
            flagged=0,
            digest=digest.of_texts(found.size, found.criteria),
        ),
    )


def lems(record: Record) -> list[Taken]:
    """The decisions of Lem's on record."""
    return [
        one
        for one in record.task.decisions
        if isinstance(one, Taken) and one.by == "lem"
    ]
