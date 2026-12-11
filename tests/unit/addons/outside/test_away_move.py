"""The move of a talk's open questions to the Inbox while the owner is away from the Mac: the board
server's own step at each pass of its Inbox turn (task 3 of
`docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`, criteria 1, 2, 3, 7, 8 and 9).

The Mac's idle time and its lock are facts a case gives (`fakes/mac.py`), the Inbox is the fake
Plannotator, and agterm is the fake terminal: no case reads the owner's Mac or sends to his Inbox.
A case runs the step's pass over the workspace's tasks (`moves.passed`), as the server's pass
does with its real ports (`move_step.py`), and reads its log as the server's log has it."""

import logging
import time
from datetime import timedelta
from typing import TYPE_CHECKING

import pytest

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.mac import FakeMac
from fakes.plannotator import FakePlannotator
from fakes.ports import fake_ports
from fakes.terminal import FakeTerminal
from lem.addons.inbox import move_step, moves
from lem.addons.inbox.away_read import Away
from lem.app.sessions import log
from lem.app.sessions.acts import Open
from lem.app.sessions.here import Here
from lem.kernel import clock
from lem.model.owner.looks import Look, Session
from lem.ports.mac import Presence
from lem.ports.terminal import Pane
from lem.store import places, tasks
from unit.asks import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.asks import Ask
    from lem.records.base import Moment

# The session agterm shows for the task, and its name.
PANE = "session-1"
LOGGER = "lem.addons.inbox.move_step"


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    """The workspace `shop` with no task yet."""
    return world.workspace(tmp_path / "shop")


@pytest.fixture
def fake() -> FakePlannotator:
    """The owner's Inbox on this Mac."""
    return FakePlannotator(session=world.SESSION)


def idle(seconds: int) -> FakeMac:
    """A Mac with no key or mouse input for `seconds`, its screen not locked."""
    return FakeMac(said=Presence(idle=timedelta(seconds=seconds)))


def locked(now: Moment, seconds: int, idle_seconds: int = 30) -> FakeMac:
    """A Mac whose screen locked `seconds` before `now`, its last input `idle_seconds` ago."""
    since = now - timedelta(seconds=seconds)
    return FakeMac(
        said=Presence(idle=timedelta(seconds=idle_seconds), locked_since=since)
    )


def paged(checkout: Path, fake: FakePlannotator, tmp_path: Path) -> Ask:
    """The task in its interview, with a page of its three questions over its session, as Lem
    0.4.27 put a talk's page (`world.session_page`)."""
    world.task(checkout)
    path = world.ask_file(tmp_path / "session", world.INTERVIEW_ASK, "ask-0.md")
    ask = world.session_page(checkout, path)
    assert (ask.place, fake.messages) == ("session", [])
    world.opened(checkout, ask)
    return world.ask_of(checkout)


def looks(checkout: Path, *slugs: str) -> tuple[Look, ...]:
    """The tasks `slugs` as the server's look reads them now, each with a live session."""
    session = Session(live=True, since=world.EARLY)
    state = checkout / places.STATE
    return tuple(Look(record=tasks.read(state, one), session=session) for one in slugs)


class Pass:
    """One pass of the server over the workspace: the Mac it reads, the Inbox, whether this Mac
    shows each task's session, the time left, and the sessions it woke."""

    def __init__(
        self,
        checkout: Path,
        fake: FakePlannotator,
        mac: FakeMac,
        now: Moment,
    ) -> None:
        self.checkout = checkout
        self.fake = fake
        self.mac = mac
        self.now = now
        self.woke: list[str] = []
        self.elsewhere: set[str] = set()
        self.why: str | None = None
        self.left = 60.0

    def wake(self, slug: str) -> bool:
        self.woke.append(slug)
        return True

    def ran(self, *slugs: str) -> moves.Mover:
        """Run the pass over the tasks `slugs`; the mover, with what it did."""
        mover = moves.Mover(
            state=self.checkout / places.STATE,
            now=self.now,
            space=None,
            mac=Away(mac=self.mac, now=self.now),
            inbox=lambda: (self.fake, self.why),
            shown=lambda slug: slug not in self.elsewhere,
            wake=self.wake,
            until=time.monotonic() + self.left,
        )
        wanted = tuple(filter(moves.wanted, looks(self.checkout, *slugs)))
        moves.passed(mover, wanted)
        return mover


def asked(fake: FakePlannotator) -> list[tuple[str | None, int]]:
    """Each message of the fake Inbox that asks questions: its thread and its number of
    questions."""
    return [
        (message.thread, len(sent.questions))
        for sent, message in fake.messages
        if sent.questions
    ]


def states_of(checkout: Path, ask_id: str, slug: str = world.SLUG) -> list[str]:
    """The state of each question of the ask `ask_id` as the record holds it now."""
    found = tasks.read(checkout / places.STATE, slug).task.asks
    ask = next(one for one in found if one.id == ask_id)
    return [one.state for one in ask.questions]


def logged(
    checkout: Path, mover: moves.Mover, caplog: pytest.LogCaptureFixture
) -> list[str]:
    """The server's log lines of the pass `mover` made, as `serve.log` gets them."""
    caplog.clear()
    with caplog.at_level(logging.WARNING, logger=LOGGER):
        move_step.said(places.workspace(checkout), mover)
    return [record.getMessage() for record in caplog.records]


# Criteria 1 and 9.
def test_ten_minutes_with_no_input_move_the_page_s_questions_and_close_the_page(
    checkout: Path,
    fake: FakePlannotator,
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    ask = paged(checkout, fake, tmp_path)
    now = clock.now()
    early = Pass(checkout, fake, idle(599), now).ran(world.SLUG)
    assert (asked(fake), early.moved, early.problems) == ([], [], {})
    assert states_of(checkout, ask.id) == ["open"] * 3

    one = Pass(checkout, fake, idle(612), now)
    mover = one.ran(world.SLUG)
    assert asked(fake) == [(world.SLUG, 3)]
    assert states_of(checkout, ask.id) == ["withdrawn"] * 3
    # The page over the session closes in the same pass, and the session hears of it.
    assert [page.pid for page in fake.stopped] == [world.PAGE_PID + 1]
    assert one.woke == [world.SLUG]
    assert mover.problems == {}
    assert one.mac.reads == 1
    line = (
        f"lem serve: shop: moved {world.SLUG} (3 questions) to the Inbox: "
        "no input for 612 s, screen not locked"
    )
    assert logged(checkout, mover, caplog) == [line]

    # The next pass moves nothing again, and wakes nobody.
    again = Pass(checkout, fake, idle(622), now)
    assert again.ran(world.SLUG).moved == []
    assert (len(asked(fake)), again.woke) == (1, [])


def opened_in(checkout: Path, terminal: FakeTerminal, slug: str) -> Here:
    """The workspace on the fake ports, with the task's live session in agterm."""
    where = places.workspace(checkout)
    git = ModelGit(checkout=checkout)
    called = Here(where=where, ports=fake_ports(git, LocalForge(remote=git), terminal))
    folder = called.folder(slug)
    log.append(
        folder,
        Open(at=world.EARLY, session=PANE, name=slug, phase="shape", why="new"),
    )
    terminal.panes[PANE] = Pane(id=PANE, name=slug)
    return called


# Criterion 7.
def test_a_session_another_mac_presents_keeps_its_questions_until_that_window_closes(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = paged(checkout, fake, tmp_path)
    terminal = FakeTerminal(presenting={PANE})
    called = opened_in(checkout, terminal, world.SLUG)
    now = clock.now()
    one = Pass(checkout, fake, locked(now, 600), now)
    mover = moves.Mover(
        state=checkout / places.STATE,
        now=now,
        space=None,
        mac=Away(mac=one.mac, now=now),
        inbox=lambda: (fake, None),
        shown=lambda slug: move_step.shown_here(called, slug),
        wake=one.wake,
        until=time.monotonic() + 60,
    )
    moves.passed(mover, looks(checkout, world.SLUG))
    assert (asked(fake), mover.problems) == ([], {})
    assert states_of(checkout, ask.id) == ["open"] * 3

    # The owner closes the window on his other Mac: the next pass moves the questions.
    terminal.presenting.clear()
    moves.passed(mover, looks(checkout, world.SLUG))
    assert asked(fake) == [(world.SLUG, 3)]
    assert states_of(checkout, ask.id) == ["withdrawn"] * 3
