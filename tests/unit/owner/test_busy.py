"""The owner's "busy" and "back": every task of the machine goes alone with his merge mark, a
request somebody else wrote keeps its criteria for his yes, and "back" ends only what "busy"
started (criteria 7 and 8 of `docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`,
task 1; decisions 2 and 6 of the task). A "back" said while the sweep reads his Inbox wins
(question 1 of the plan talk of `docs/plans/2026-12-05-go-alone-review-fixes.md`); the cases of a
late "busy" (criterion 4) are in `test_busy_marks.py`. The owner's typed `lem owner busy` wakes
the live session of a task with no question that waits, also when he types it a second time
(criterion 2 of `docs/plans/2026-12-05-go-alone-second-review-fixes.md`), and a sweep that a
newer word of his stopped wakes none."""

import dataclasses
import os
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from lem.app.decisions.writing import updated
from lem.app.owner import busy
from lem.app.sessions.opening import open_session
from lem.app.tasks import alone, alone_acts, alone_read, listing
from lem.app.tasks import open as opening
from lem.app.tasks.alone_reach import Reach
from lem.app.tasks.opening import Asked
from lem.board import workspaces
from lem.cli.owner import busy as typed_busy
from lem.cli.owner import machine as owner_machine
from lem.kernel import clock, folders, paths
from lem.kernel.errors import Fault
from lem.model.asks import kept
from lem.model.decisions import marks
from lem.model.owner import owed
from lem.model.task.alone_word import Word
from lem.records.asks import CriteriaWait
from lem.records.busy import Busy
from lem.records.decisions import Taken
from lem.records.landing.merge import MergeIntent
from lem.records.landing.record import Landing
from lem.records.task import Shape
from lem.store import busy as busy_file
from lem.store import places
from unit.asks import world as asks
from unit.landing.worlds import TIP
from unit.owner import alone_world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_threads import Thread
    from unit.owner.alone_world import World

EIGHT = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)
FIVE_PAST = EIGHT + timedelta(minutes=5)
NOON = datetime(2026, 12, 5, 12, 0, tzinfo=UTC)
GIFT = "gift-note-in-export"
EXPORT = alone_world.SLUG
BUSY_LINE = "No longer asked: you are busy"
WOKE = f"lem: {EXPORT} owner"


def home() -> Path:
    return paths.home(os.environ)


def word(said: str, at: datetime = EIGHT) -> Busy:
    return msgspec.convert({"word": said, "at": at, "machine": "macbook"}, Busy)


class Machine:
    """The machine's board, with each repository's world and its reach."""

    def __init__(self, *worlds: World) -> None:
        self.worlds = {one.checkout: one for one in worlds}
        for one in worlds:
            workspaces.changed(home(), str(one.checkout), add=True)

    def bind(self, folder: Path) -> Reach:
        return self.worlds[folder].reach

    def busied(self, at: datetime = EIGHT) -> busy.Heard:
        checkouts = tuple(self.worlds)
        return busy.busied(home(), checkouts, word("busy", at), self.bind)

    def backed(self, at: datetime = NOON) -> busy.Heard:
        return busy.backed(home(), tuple(self.worlds), word("back", at))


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


def shown(where: World, slug: str) -> listing.Row:
    return listing.shown(where.checkout, slug)


@pytest.mark.usefixtures("asked_as_before")
def test_busy_then_go_alone_then_back_as_criterion_8_tells_it(shop: World) -> None:
    machine = Machine(shop)
    heard = machine.busied()
    assert (heard.word, heard.since, heard.written) == ("busy", EIGHT, True)
    (repository,) = heard.repositories
    assert set(repository.marked) == {EXPORT, GIFT}
    assert {one.task for one in repository.went} == {EXPORT, GIFT}
    stamp = "busy since 2026-12-05 08:00 UTC"
    assert merge_marks(shop, EXPORT) == [stamp]
    assert merge_marks(shop, GIFT) == [stamp]
    withdrawn = [m.body for _, m in shop.inbox.messages if m.supersedes]
    assert withdrawn == [BUSY_LINE]
    assert (shown(shop, EXPORT).alone, shown(shop, EXPORT).alone_by) == (True, "busy")
    shop.said("alone", at=FIVE_PAST, slug=GIFT)
    assert merge_marks(shop, GIFT) == [stamp]
    back = machine.backed()
    assert back.repositories[0].back == (EXPORT,)
    assert (shown(shop, EXPORT).alone, shown(shop, GIFT).alone) == (False, True)
    assert shown(shop, GIFT).alone_by == "word"
    for slug in (EXPORT, GIFT):
        assert shop.read(slug).task.owner_review == EIGHT


def test_a_request_somebody_else_wrote_keeps_its_criteria_for_his_yes_while_he_is_busy(
    tmp_path: Path,
) -> None:
    found = alone_world.world_of(tmp_path / "shop")
    someone = Shape(type="feat", why="a ticket", track="full", someone_else=True)
    asks.task(found.checkout, shape=someone)
    found.put()
    ask = found.read().task.asks[0]
    bound = replace(ask, criteria=CriteriaWait(question="w1", shown="x"))
    updated(found.checkout / places.STATE, EXPORT, lambda r: kept.kept(r, bound))
    Machine(found).busied()
    row = shown(found, EXPORT)
    assert (row.alone, row.alone_by, row.criteria_his) == (True, "busy", True)
    assert all(one.state == "open" for one in found.read().task.asks[0].questions)
    assert [m for _, m in found.inbox.messages if m.supersedes] == []
    assert not owed.owes(found.read(), word("busy"))
    found.said("alone", at=FIVE_PAST)
    row = shown(found, EXPORT)
    assert (row.alone_by, row.criteria_his) == ("word", False)
    assert all(one.state == "withdrawn" for one in found.read().task.asks[0].questions)


def test_busy_reaches_every_repository_of_the_machines_board(
    tmp_path: Path, shop: World
) -> None:
    other = alone_world.world_of(tmp_path / "other")
    asks.task(other.checkout, slug="fix-the-login")
    asks.task(other.checkout, slug="done-before", status="landed")
    heard = Machine(shop, other).busied()
    assert [one.checkout for one in heard.repositories] == [
        str(shop.checkout),
        str(other.checkout),
    ]
    assert heard.repositories[1].marked == ("fix-the-login",)
    assert other.read("fix-the-login").task.owner_review == EIGHT
    assert other.read("done-before").task.owner_review is None


def test_a_stop_after_the_marks_leaves_marks_only_and_the_next_busy_finishes(
    shop: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    machine = Machine(shop)

    def stopped(home_folder: Path, heard: Busy) -> tuple[Busy, bool]:
        raise Fault("the command stopped")

    with monkeypatch.context() as patched:
        patched.setattr(busy.busy, "said", stopped)
        with pytest.raises(Fault):
            machine.busied()
    assert shop.read(EXPORT).task.owner_review == EIGHT
    assert busy_file.read(home()) is None
    assert shown(shop, EXPORT).alone is False
    assert all(one.state == "open" for one in shop.read().task.asks[0].questions)
    machine.busied(EIGHT + timedelta(minutes=1))
    assert busy_file.read(home()) == word("busy", EIGHT + timedelta(minutes=1))
    assert merge_marks(shop, EXPORT) == ["busy since 2026-12-05 08:00 UTC"]
    assert all(one.state == "withdrawn" for one in shop.read().task.asks[0].questions)


def test_each_busy_while_he_is_busy_sweeps_also_one_not_newer_than_the_file(
    shop: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    machine = Machine(shop)
    machine.busied()
    # An ask whose send began before the file said busy: `lem ask put` read no word.
    with monkeypatch.context() as before_the_file:
        before_the_file.setattr(alone_read, "word", lambda: None)
        shop.put(
            alone_world.INTERVIEW.replace("Which export form?", "Which export name?")
        )
    again = machine.busied(EIGHT - timedelta(minutes=1))
    assert (again.written, again.since) == (False, EIGHT)
    asked = shop.read().task.asks
    assert all(one.state == "withdrawn" for ask in asked for one in ask.questions)


def test_a_busy_older_than_the_files_back_marks_no_task(shop: World) -> None:
    machine = Machine(shop)
    machine.backed()
    late = machine.busied()
    assert (late.word, late.since, late.written) == ("back", NOON, False)
    assert late.repositories[0].marked == ()
    for slug in (EXPORT, GIFT):
        assert shop.read(slug).task.owner_review is None
        assert merge_marks(shop, slug) == []
    assert shown(shop, EXPORT).alone is False
    assert all(one.state == "open" for one in shop.read().task.asks[0].questions)


def test_busy_leaves_a_task_whose_merge_went_to_github_as_it_is(shop: World) -> None:
    intent = MergeIntent(tip=TIP, by="merger", via="server", at=EIGHT)
    state = shop.checkout / places.STATE
    updated(state, GIFT, lambda record: replace(record, landing=Landing(intent=intent)))
    (repository,) = Machine(shop).busied().repositories
    assert repository.marked == (EXPORT,)
    assert GIFT not in {one.task for one in repository.went}
    assert shop.read(GIFT).task.owner_review is None
    assert merge_marks(shop, GIFT) == []


def woke(where: World) -> list[str]:
    """Each line that woke export-notes-in-order's live session."""
    return [line for _, line in where.terminal.told if line == WOKE]


def live(where: World) -> None:
    """export-notes-in-order's session is live, opened before 08:00's word."""
    open_session(where.reach.here, EXPORT, "new", None, EIGHT)


def test_a_with_me_written_during_the_busy_sweep_keeps_the_tasks_questions(
    shop: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    live(shop)
    inbox = shop.inbox
    reads = inbox.thread
    # The owner says "with me" in the task's own session, so his word wakes no session itself.
    inside = Reach(
        here=dataclasses.replace(shop.reach.here, caller="session-1"), inbox=inbox
    )

    def read_while_with_me(thread_id: str) -> Thread:
        alone.said(inside, EXPORT, Word(said="with-me", at=NOON))
        monkeypatch.setattr(inbox, "thread", reads)
        return reads(thread_id)

    monkeypatch.setattr(inbox, "thread", read_while_with_me)
    heard = Machine(shop).busied()
    assert heard.written
    (repository,) = heard.repositories
    (went,) = [one for one in repository.went if one.task == EXPORT]
    assert (went.changed, went.woke) == (False, False)
    assert shop.read(EXPORT).task.mode == "with-owner"
    assert all(one.state == "open" for one in shop.read().task.asks[0].questions)
    assert [m for _, m in shop.inbox.messages if m.supersedes] == []
    assert woke(shop) == []


def test_a_back_said_while_the_sweep_reads_his_inbox_leaves_the_question_open(
    shop: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    inbox = shop.inbox
    reads = inbox.thread

    def read_while_back(thread_id: str) -> Thread:
        busy_file.said(home(), word("back", NOON))
        return reads(thread_id)

    monkeypatch.setattr(inbox, "thread", read_while_back)
    live(shop)
    heard = Machine(shop).busied()
    assert busy_file.read(home()) == word("back", NOON)
    assert {one.changed for one in heard.repositories[0].went} == {False}
    assert {one.woke for one in heard.repositories[0].went} == {False}
    assert woke(shop) == []
    asked = shop.read().task
    assert all(one.state == "open" for one in asked.asks[0].questions)
    assert [
        one for one in asked.decisions if isinstance(one, Taken) and one.by == "lem"
    ] == []
    assert [m for _, m in inbox.messages if m.supersedes] == []
    assert shown(shop, EXPORT).alone is False


@pytest.fixture
def building(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> World:
    """export-notes-in-order in its build, with its session live and no question of it that
    waits, on the machine's board; `lem owner busy` reaches it, with the clock held at 08:00."""
    found = alone_world.world_of(tmp_path / "shop")
    asks.task(found.checkout, status="building", hold=None)
    board = Machine(found)
    live(found)
    monkeypatch.setattr(owner_machine, "reach_of", board.bind)
    monkeypatch.setattr(clock, "now", lambda: EIGHT)
    return found


def typed() -> None:
    """The owner types `lem owner busy` in another session."""
    typed_busy.run(typed_busy.Call())


def test_criterion_2_a_typed_busy_wakes_a_task_with_no_question_that_waits(
    building: World,
) -> None:
    assert building.read().task.asks == ()
    typed()
    assert woke(building) == [WOKE]
    assert listing.shown(building.checkout, EXPORT).alone_by == "busy"


def test_criterion_2_a_second_typed_busy_wakes_the_session_a_stopped_first_did_not(
    building: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    def stopped(*_given: object) -> bool:
        raise Fault("the command stopped")

    with monkeypatch.context() as before_the_wake:
        before_the_wake.setattr(alone_acts, "woken", stopped)
        with pytest.raises(Fault):
            typed()
    written = busy_file.read(home())
    assert written is not None
    assert (written.word, written.at) == ("busy", EIGHT)
    assert woke(building) == []
    typed()
    assert woke(building) == [WOKE]


def test_a_task_opened_while_he_is_busy_starts_alone_with_his_merge_mark(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "shop")
    busy_file.said(home(), word("busy"))
    asked = Asked(slug="new-while-busy", ask="add a gift note")
    opening.opened(where.checkout, asked)
    row = listing.shown(where.checkout, "new-while-busy")
    assert (row.alone, row.alone_by) == (True, "busy")
    assert row.owner_review is not None


def test_the_busy_file_keeps_the_newest_word_and_reads_no_old_owner_json(
    tmp_path: Path,
) -> None:
    folder = folders.home_marked(home())
    (folder / "owner.json").write_text('{"away": true}\n', encoding="utf-8")
    assert busy_file.read(folder) is None
    assert busy_file.said(folder, word("busy")) == (word("busy"), True)
    assert busy_file.said(folder, word("back", EIGHT)) == (word("busy"), False)
    assert busy_file.said(folder, word("back", NOON)) == (word("back", NOON), True)
    assert busy_file.read(folder) == word("back", NOON)
