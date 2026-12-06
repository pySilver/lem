"""The board server tries the owner's "busy" again at each look of the Inbox, after every
workspace's look and only while the Inbox runs: the first try that the Inbox answers sends a task
that a "busy" could not take alone, and after "back" nothing is tried again, also a "back" replied
in another workspace's thread at the same look
(`docs/plans/2026-12-06-busy-line-names-what-was-left.md`, criteria 3 and 4, task 2). The Inbox is
the fake port; the take of the owner's words before the looks and the look of each workspace are
stand-ins, and the server's status call of the Inbox gives what the case says."""

import dataclasses
import os
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

import pytest

from lem.addons.inbox import door, schedule
from lem.addons.inbox.messages import Door
from lem.app.owner import busy, busy_heard, heard_inbox
from lem.app.tasks import alone_reach
from lem.board import workspaces
from lem.kernel import paths
from lem.kernel.errors import Fault
from lem.model.owner import held
from lem.model.owner.looks import Look
from lem.ports.plannotator_inbox import Message
from lem.records.busy import Busy
from lem.records.decisions import Taken
from lem.store import busy as busy_file
from lem.store import places
from unit.asks import world as asks
from unit.owner import alone_world

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.app.tasks.alone_reach import Reach
    from unit.owner.alone_world import World

EIGHT = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)
BUSY = Busy(word="busy", at=EIGHT, machine="macbook")
BACK = Busy(word="back", at=EIGHT + timedelta(minutes=3), machine="macbook")
EXPORT = alone_world.SLUG
GIFT = "gift-note-in-export"
OPEN = Door(running=True, url="http://127.0.0.1:19080")
SHUT = Door(why="not running", said="the Inbox is not running")
BUSY_LINE = "No longer asked: you are busy"

type Looked = Callable[[schedule.Target], str | None]
type Heard = Callable[[tuple[schedule.Target, ...]], None]


@pytest.fixture(autouse=True)
def own_home(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Each case has a home of its own: the owner's word in `busy.json` is one case's."""
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))


def home() -> Path:
    return paths.home(os.environ)


def served(world: World) -> Reach:
    """The reach of a word that the server takes in the workspace of `world`: in no session."""
    return dataclasses.replace(
        world.reach, here=dataclasses.replace(world.reach.here, caller=None)
    )


@dataclasses.dataclass
class Board:
    """The board's server on one machine: its workspaces, the status of the Inbox it reads, the
    look of each workspace, and each problem the poll reported."""

    worlds: dict[Path, World]
    monkeypatch: pytest.MonkeyPatch
    problems: dict[str, str] = dataclasses.field(default_factory=dict)

    def bind(self, folder: Path) -> Reach:
        return served(self.worlds[folder])

    def busied(self) -> busy.Heard:
        """The owner's typed "busy" at 08:00."""
        return busy.busied(home(), tuple(self.worlds), BUSY, self.bind)

    def targets(self) -> tuple[schedule.Target, ...]:
        return tuple(
            schedule.Target(
                where=places.workspace(checkout),
                url=None,
                host="macbook",
                name=checkout.name,
            )
            for checkout in self.worlds
        )

    def report(self, name: str, problem: str | None) -> None:
        if problem is None:
            self.problems.pop(name, None)
        else:
            self.problems[name] = problem

    def polled(
        self,
        status: Door = OPEN,
        look: Looked | None = None,
        heard: Heard | None = None,
    ) -> None:
        """One look of the server's Inbox poll, with the Inbox's status `status`, `heard` as
        the take of the owner's words of every workspace before the looks, and `look` as each
        workspace's own look (none that does anything by default)."""

        def bound(folder: Path, environ: object) -> Reach:
            return self.bind(folder)

        def words(
            listed: tuple[schedule.Target, ...], now: object
        ) -> schedule.Problems:
            if heard is not None:
                heard(listed)
            return tuple(None for _ in listed)

        self.monkeypatch.setattr(door, "status", lambda: status)
        self.monkeypatch.setattr(alone_reach, "served", bound)
        self.monkeypatch.setattr(schedule, "heard_of", words)
        self.monkeypatch.setattr(
            schedule, "problem_of", lambda target, now: look and look(target)
        )
        schedule.cycle(self.targets, self.report)


def board_of(monkeypatch: pytest.MonkeyPatch, *worlds: World) -> Board:
    for one in worlds:
        workspaces.changed(home(), str(one.checkout), add=True)
    return Board(worlds={one.checkout: one for one in worlds}, monkeypatch=monkeypatch)


@pytest.fixture
def shop(tmp_path: Path) -> World:
    """export-notes-in-order in its interview, its question "Keep an empty cell for a missing
    note?" in his Inbox as Lem 0.4.23 sent it (a talk's question waits in the session today)."""
    found = alone_world.world_of(tmp_path / "shop")
    asks.task(found.checkout)
    found.put()
    alone_world.sent_as_before(found)
    return found


@pytest.fixture
def studio(tmp_path: Path) -> World:
    """gift-note-in-export in its build, in a second workspace of the machine."""
    found = alone_world.world_of(tmp_path / "studio")
    asks.task(found.checkout, slug=GIFT, status="building", hold=None)
    return found


def left_by_busy(board: Board, world: World) -> None:
    """The owner's "busy" at 08:00 while the Inbox does not run: it leaves export-notes-in-order
    with its question open. Its row is not checked here: it is criterion 2's, and a case of a
    later look checks it after that look."""
    world.inbox.inbox_runs = False
    heard = board.busied()
    assert any(one.startswith(f"{EXPORT}: ") for one in heard.repositories[0].left)
    assert unanswered(world)
    world.inbox.inbox_runs = True


def picks(world: World) -> list[Taken]:
    return [
        one
        for one in world.read().task.decisions
        if isinstance(one, Taken) and one.by == "lem"
    ]


def withdrawals(world: World) -> list[str]:
    return [m.body for _, m in world.inbox.messages if m.supersedes]


def waits_for_him(world: World) -> list[str]:
    look = Look(record=world.read(), busy=busy_file.read(home()))
    return [row.task for row in held.hold_rows(look)]


def unanswered(world: World) -> bool:
    """Nothing took the owner's question: open, no pick, no withdrawal."""
    questions = [one for ask in world.read().task.asks for one in ask.questions]
    return (
        all(one.state == "open" for one in questions)
        and picks(world) == []
        and withdrawals(world) == []
    )


def still_his(world: World) -> bool:
    """The question waits for the owner: nothing took it, and its row shown."""
    return unanswered(world) and waits_for_him(world) == [EXPORT]


def test_criterion_3_the_first_look_the_inbox_answers_sends_the_task_alone(
    shop: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    board = board_of(monkeypatch, shop)
    left_by_busy(board, shop)
    shop.inbox.inbox_runs = False
    board.polled(SHUT)
    assert unanswered(shop)
    shop.inbox.inbox_runs = True
    board.polled()
    assert all(
        one.state == "withdrawn"
        for ask in shop.read().task.asks
        for one in ask.questions
    )
    assert withdrawals(shop) == [BUSY_LINE]
    assert picks(shop) != []
    assert waits_for_him(shop) == []
    assert board.problems == {}


def test_a_look_whose_inbox_status_says_it_does_not_run_tries_nothing(
    shop: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    board = board_of(monkeypatch, shop)
    left_by_busy(board, shop)
    board.polled(SHUT)
    assert still_his(shop)
    assert board.problems == {}


def test_criterion_4_after_back_the_look_tries_no_task_again(
    shop: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    board = board_of(monkeypatch, shop)
    left_by_busy(board, shop)
    busy.backed(home(), tuple(board.worlds), BACK)
    board.polled()
    assert still_his(shop)
    assert busy_file.read(home()) == BACK


def test_criterion_4_a_back_replied_in_another_workspaces_thread_wins_at_the_same_look(
    shop: World, studio: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    board = board_of(monkeypatch, shop, studio)
    left_by_busy(board, shop)
    thread = studio.inbox.send(Message(thread=GIFT, body="# The plan to read"))
    studio.inbox.owner_reply(thread.thread_id, "back", at=BACK.at)
    machine = busy_heard.Machine(
        home=home(), name="macbook", checkouts=tuple(board.worlds), bind=board.bind
    )
    looked: list[str] = []

    def heard(listed: tuple[schedule.Target, ...]) -> None:
        """The take of the owner's words in the threads of every workspace, before any look;
        the studio's holds his "back"."""
        looked.extend(target.where.checkout.name for target in listed)
        heard_inbox.from_inbox(served(studio), machine, GIFT)

    board.polled(heard=heard)
    assert looked == ["shop", "studio"]
    assert busy_file.read(home()) == BACK
    assert still_his(shop)


def test_a_fault_in_one_workspace_is_its_problem_and_the_next_is_tried(
    shop: World, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    other = alone_world.world_of(tmp_path / "studio")
    asks.task(other.checkout)
    other.put()
    alone_world.sent_as_before(other)
    board = board_of(monkeypatch, shop, other)
    shop.inbox.inbox_runs = False
    other.inbox.inbox_runs = False
    board.busied()
    shop.inbox.inbox_runs = True
    other.inbox.inbox_runs = True
    good = board.bind

    def bind(folder: Path) -> Reach:
        if folder == shop.checkout:
            raise Fault("the ports of shop could not be bound")
        return good(folder)

    monkeypatch.setattr(board, "bind", bind)
    board.polled()
    assert board.problems == {
        "shop": "the owner's busy tried again in shop: the ports of shop could not be bound"
    }
    assert still_his(shop)
    assert withdrawals(other) == [BUSY_LINE]
    assert waits_for_him(other) == []


def test_a_fault_of_the_try_again_keeps_the_problem_of_the_look_beside_it(
    shop: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    board = board_of(monkeypatch, shop)
    left_by_busy(board, shop)

    def bind(folder: Path) -> Reach:
        raise Fault("the ports of shop could not be bound")

    def look(target: schedule.Target) -> str:
        return "the Inbox's threads could not be read"

    monkeypatch.setattr(board, "bind", bind)
    board.polled(look=look)
    assert board.problems == {
        "shop": "the Inbox's threads could not be read; the owner's busy tried again in "
        "shop: the ports of shop could not be bound"
    }
