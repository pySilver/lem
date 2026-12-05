"""A late "busy" marks no task whose "with me" is newer: the task gets no merge mark of the owner's,
also when his "with me" is written after the list of the marks and before their write (criterion
4 and question 2 of the plan talk of `docs/plans/2026-12-05-go-alone-review-fixes.md`). The file
imports nothing that the base lacks, so on the base each case fails at the mark itself."""

import os
from datetime import UTC, datetime
from typing import TYPE_CHECKING

import msgspec
import pytest

from lem.app.owner import busy, busy_marks
from lem.app.tasks import listing
from lem.board import workspaces
from lem.kernel import paths
from lem.model.decisions import marks
from lem.model.task import went_alone
from lem.records.busy import Busy
from lem.records.decisions import Taken
from lem.store import places
from unit.asks import world as asks
from unit.owner import alone_world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.tasks.alone_reach import Reach
    from unit.owner.alone_world import World

NINE = datetime(2026, 12, 5, 9, 0, tzinfo=UTC)
TEN = datetime(2026, 12, 5, 10, 0, tzinfo=UTC)
GIFT = "gift-note-in-export"
EXPORT = alone_world.SLUG


def home() -> Path:
    return paths.home(os.environ)


def word(said: str, at: datetime) -> Busy:
    return msgspec.convert({"word": said, "at": at, "machine": "macbook"}, Busy)


class Machine:
    """The machine's board, with each repository's world and its reach."""

    def __init__(self, *worlds: World) -> None:
        self.worlds = {one.checkout: one for one in worlds}
        for one in worlds:
            workspaces.changed(home(), str(one.checkout), add=True)

    def bind(self, folder: Path) -> Reach:
        return self.worlds[folder].reach

    def busied(self, at: datetime) -> busy.Heard:
        checkouts = tuple(self.worlds)
        return busy.busied(home(), checkouts, word("busy", at), self.bind)


@pytest.fixture
def shop(tmp_path: Path) -> World:
    """export-notes-in-order in its interview, its ask in his Inbox, and gift-note-in-export
    in its build."""
    found = alone_world.world_of(tmp_path / "shop")
    asks.task(found.checkout)
    asks.task(found.checkout, slug=GIFT, status="building", hold=None)
    found.put()
    return found


def merge_marks(record_of: World, slug: str) -> list[str]:
    return [
        one.why
        for one in record_of.read(slug).task.decisions
        if isinstance(one, Taken) and one.what == marks.REVIEW
    ]


def test_criterion_4_a_late_busy_leaves_no_mark_on_a_task_whose_with_me_is_newer(
    shop: World,
) -> None:
    shop.said("with-me", at=TEN, slug=GIFT)
    (repository,) = Machine(shop).busied(NINE).repositories
    assert repository.marked == (EXPORT,)
    assert GIFT not in {one.task for one in repository.went}
    gift = shop.read(GIFT).task
    assert gift.owner_review is None
    assert merge_marks(shop, GIFT) == []
    assert went_alone.since(gift) is None
    assert listing.shown(shop.checkout, GIFT).alone is False
    assert shop.read(EXPORT).task.owner_review == NINE


def test_a_with_me_written_after_the_list_of_the_marks_still_wins_at_the_write(
    shop: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    state = shop.checkout / places.STATE
    listed = busy_marks.going(state)
    shop.said("with-me", at=TEN, slug=GIFT)
    monkeypatch.setattr(busy_marks, "going", lambda _state: listed)
    assert busy_marks.marked(state, word("busy", NINE)) == (EXPORT,)
    assert shop.read(GIFT).task.owner_review is None
    assert merge_marks(shop, GIFT) == []
    assert shop.read(EXPORT).task.owner_review == NINE
