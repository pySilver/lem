"""The write of a word on one task reads the word again under the task's lock: a word that holds
when its write is made and no longer under the lock takes no pick and writes nothing
(`docs/plans/2026-12-06-busy-line-names-what-was-left.md`, criterion 4, task 2, question 1 of the
plan talk). The sweep of the server's try again under that lock is
`test_busy_back_under_lock.py`."""

from datetime import UTC, datetime
from typing import TYPE_CHECKING

import pytest

from lem.app.tasks import alone_one, alone_way
from lem.model.task.alone_word import BUSY as SAID_BUSY
from lem.model.task.alone_word import Word
from lem.records.decisions import Taken
from unit.asks import world as asks
from unit.owner import alone_world

if TYPE_CHECKING:
    from pathlib import Path

    from unit.owner.alone_world import World

EIGHT = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)
EXPORT = alone_world.SLUG


@pytest.fixture(autouse=True)
def own_home(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Each case has a home of its own: the owner's word in `busy.json` is one case's."""
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))


@pytest.fixture
def shop(tmp_path: Path) -> World:
    """export-notes-in-order in its interview, its question in his Inbox."""
    found = alone_world.world_of(tmp_path / "shop")
    asks.task(found.checkout)
    found.put()
    return found


def unchanged(world: World, revision: int) -> bool:
    """The task as it was: its revision, every question open, no pick and no withdrawal."""
    record = world.read()
    lem_picks = [
        one
        for one in record.task.decisions
        if isinstance(one, Taken) and one.by == "lem"
    ]
    return (
        record.revision == revision
        and all(
            one.state == "open" for ask in record.task.asks for one in ask.questions
        )
        and lem_picks == []
        and [m for _, m in world.inbox.messages if m.supersedes] == []
    )


def test_a_word_that_holds_at_the_make_and_not_under_the_lock_writes_nothing(
    shop: World,
) -> None:
    answers = iter((True, False, False))
    revision = shop.read().revision
    word = Word(said=SAID_BUSY, at=EIGHT)
    way = alone_way.Way(holds=lambda: next(answers))
    went = alone_one.gone(shop.reach, EXPORT, word, way)
    assert (went.changed, went.picks) == (False, ())
    assert unchanged(shop, revision)
