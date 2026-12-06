"""The sweep of the owner's "busy" reads his word again under the task's lock: a "back" written
while the sweep's write waits for that lock takes no pick and writes nothing, for every sweep, the
server's try again among them (`docs/plans/2026-12-06-busy-line-names-what-was-left.md`, criterion
4, task 2, question 1 of the plan talk)."""

import os
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

import pytest

from lem.app.owner import busy, busy_repos
from lem.app.tasks import alone_one, alone_way
from lem.kernel import paths
from lem.model.task.alone_word import BUSY as SAID_BUSY
from lem.model.task.alone_word import Word
from lem.records.busy import Busy
from lem.records.decisions import Taken
from lem.store import busy as busy_file
from lem.store import tasks
from unit.asks import world as asks
from unit.owner import alone_world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.tasks.alone_reach import Reach
    from lem.records.record import Record
    from unit.owner.alone_world import World

EIGHT = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)
BUSY = Busy(word="busy", at=EIGHT, machine="macbook")
BACK = Busy(word="back", at=EIGHT + timedelta(minutes=3), machine="macbook")
EXPORT = alone_world.SLUG


@pytest.fixture(autouse=True)
def own_home(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Each case has a home of its own: the owner's word in `busy.json` is one case's."""
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))


def home() -> Path:
    return paths.home(os.environ)


@pytest.fixture
def shop(tmp_path: Path) -> World:
    """export-notes-in-order in its interview, its question in his Inbox."""
    found = alone_world.world_of(tmp_path / "shop")
    asks.task(found.checkout)
    found.put()
    return found


def back_at_the_lock(monkeypatch: pytest.MonkeyPatch) -> list[int]:
    """The owner's "back" written while the next write of a task waits for the task's lock:
    the revision of each write that got the lock."""
    update = tasks.update
    locked: list[int] = []

    def waited(state: Path, slug: str, change: tasks.Change, expect: int) -> Record:
        busy_file.said(home(), BACK)
        locked.append(expect)
        return update(state, slug, change, expect)

    monkeypatch.setattr(tasks, "update", waited)
    return locked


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


def test_a_back_written_while_the_try_again_waits_for_the_lock_takes_no_pick(
    shop: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    def bind(folder: Path) -> Reach:
        return shop.reach

    shop.inbox.inbox_runs = False
    busy.busied(home(), (shop.checkout,), BUSY, bind)
    shop.inbox.inbox_runs = True
    revision = shop.read().revision
    locked = back_at_the_lock(monkeypatch)
    swept = busy_repos.owed(shop.checkout, bind, BUSY, home())
    assert locked == [revision]
    assert [(one.task, one.changed) for one in swept.went] == [(EXPORT, False)]
    assert swept.left == ()
    assert unchanged(shop, revision)
    assert busy_file.read(home()) == BACK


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
