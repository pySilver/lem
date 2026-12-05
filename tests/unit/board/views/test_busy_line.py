"""The board's head says "You are busy since 08:00" while the owner's word on the machine is "busy"
(criterion 7 of `docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 4): the
sidebar's notice, its mark on the folded rail, and the page's stream, which a new word moves."""

from dataclasses import replace
from datetime import datetime, timedelta
from typing import TYPE_CHECKING

import msgspec

from lem.board import watched
from lem.board.views.frame import notices, sidebar
from lem.kernel import folders
from lem.records.busy import Busy
from lem.store import busy, places
from unit.board.views import small

if TYPE_CHECKING:
    from pathlib import Path

EIGHT = datetime(2026, 12, 5, 8, 0, tzinfo=small.UTC)
NOON = EIGHT + timedelta(hours=4)
SAID = "Each question takes its recommended option until you type /lem back."


def word(said: str, at: datetime) -> Busy:
    return msgspec.convert({"word": said, "at": at, "machine": "macbook"}, Busy)


def test_busy_on_the_machine_is_a_notice_and_a_mark_of_the_folded_rail() -> None:
    seen = replace(small.world(small.task(), now=NOON), busy=word("busy", EIGHT))
    notice = notices.busy(seen)
    assert notice is not None
    assert (notice.id, notice.kind, notice.look, notice.icon) == (
        "notice-busy",
        "busy",
        "you",
        "moon",
    )
    assert (notice.head, notice.said) == ("You are busy since 08:00.", SAID)
    (flag,) = sidebar.flags((notice,))
    assert (flag.kind, flag.look, flag.icon) == ("busy", "you", "moon")
    assert flag.title == f"You are busy since 08:00. {SAID}"


def test_a_word_of_another_day_names_its_day_and_back_or_none_shows_nothing() -> None:
    world = small.world(small.task(), now=NOON + timedelta(days=1))
    shown = notices.busy(replace(world, busy=word("busy", EIGHT)))
    assert shown is not None and shown.head == "You are busy since Dec 5 08:00."
    assert notices.busy(replace(world, busy=word("back", NOON))) is None
    assert notices.busy(world) is None


def test_a_new_word_on_the_machine_moves_the_pages_stream(tmp_path: Path) -> None:
    home = folders.home_marked(tmp_path / "home")
    state = places.state_of(tmp_path / "shop")
    before = watched.look(state, home).version
    busy.said(home, word("busy", EIGHT))
    after = watched.look(state, home).version
    assert after != before
    busy.said(home, word("back", NOON))
    assert watched.look(state, home).version != after
