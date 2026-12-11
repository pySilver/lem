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
from lem.addons.inbox import door, move_step, moves, snapshot
from lem.addons.inbox import workspace as inbox_workspace
from lem.addons.inbox.away_read import Away
from lem.addons.inbox.messages import Door
from lem.app.asks import took_typed
from lem.app.asks.took_out import Typed
from lem.app.owner import forge
from lem.app.owner.looking import Looked
from lem.app.sessions import log
from lem.app.sessions.acts import Open
from lem.app.sessions.here import Here
from lem.kernel import clock
from lem.model.owner.looks import Look, Session
from lem.ports.mac import Presence, Unread
from lem.ports.terminal import Pane
from lem.records.holds import OwnerHold
from lem.store import places, tasks
from unit.asks import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.asks import Ask
    from lem.records.base import Moment

# The second task of criterion 3: its request waits on one question in its terminal.
INVOICE = "invoice-dates"
DATES = "Which dates does the invoice show, the order's or the payment's?"
REQUEST = OwnerHold(
    on="request",
    line=f"the request waits for the owner: {DATES}",
    since=world.EARLY,
    place="session",
)
# The session agterm shows for the task, and its name.
PANE = "session-1"
LOGGER = "lem.addons.inbox.move_step"


@pytest.fixture(autouse=True)
def own_home(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Point Lem's home folder into the case's own folder."""
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))


@pytest.fixture(autouse=True)
def fresh_log() -> None:
    """The server's memory of its log lines starts empty for each case."""
    move_step.SAID.lines.clear()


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


def ended_of(checkout: Path, ask_id: str) -> str | None:
    """How the first page of the ask `ask_id` ended, None while it runs."""
    found = tasks.read(checkout / places.STATE, world.SLUG).task.asks
    return next(one for one in found if one.id == ask_id).pages[0].ended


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


# Criteria 2 and 9.
def test_a_screen_locked_for_one_minute_moves_the_two_open_questions(
    checkout: Path,
    fake: FakePlannotator,
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    ask = paged(checkout, fake, tmp_path)
    took_typed.took(
        checkout, world.SLUG, Typed(question=f"{ask.id}/1", words="A"), fake
    )
    now = clock.now()
    assert Pass(checkout, fake, locked(now, 59), now).ran(world.SLUG).moved == []
    assert asked(fake) == []

    mover = Pass(checkout, fake, locked(now, 61), now).ran(world.SLUG)
    assert asked(fake) == [(world.SLUG, 2)]
    assert states_of(checkout, ask.id) == ["answered", "withdrawn", "withdrawn"]
    line = (
        f"lem serve: shop: moved {world.SLUG} (2 questions) to the Inbox: "
        "no input for 30 s, screen locked for 61 s"
    )
    assert logged(checkout, mover, caplog) == [line]


# Criterion 3.
def test_one_pass_sends_one_message_for_each_task_that_waits_in_a_talk(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    paged(checkout, fake, tmp_path)
    world.task(checkout, INVOICE, hold=REQUEST)
    now = clock.now()
    one = Pass(checkout, fake, idle(612), now)
    mover = one.ran(world.SLUG, INVOICE)
    assert asked(fake) == [(world.SLUG, 3), (INVOICE, 1)]
    assert DATES in fake.messages[-1][1].body
    assert one.woke == [world.SLUG, INVOICE]
    assert len(mover.moved) == 2
    # The Mac is read once for the pass, whatever the number of tasks.
    assert one.mac.reads == 1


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


# Criterion 8.
def test_a_move_the_inbox_does_not_take_leaves_the_questions_and_logs_once(
    checkout: Path,
    fake: FakePlannotator,
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    ask = paged(checkout, fake, tmp_path)
    now = clock.now()
    down = Pass(checkout, fake, idle(612), now)
    down.why = "the owner's Inbox does not run (not running)"
    first = down.ran(world.SLUG)
    line = (
        f"The questions of {world.SLUG} could not move to the Inbox: the owner's Inbox "
        "does not run (not running)"
    )
    assert first.problems == {world.SLUG: [line]}
    assert (asked(fake), fake.stopped, down.woke) == ([], [], [])
    assert states_of(checkout, ask.id) == ["open"] * 3
    assert ended_of(checkout, ask.id) is None
    assert logged(checkout, first, caplog) == [f"lem serve: shop: {line}"]
    # The passes after it try again, and the log adds no line while the words stay.
    second = down.ran(world.SLUG)
    assert second.problems == {world.SLUG: [line]}
    assert logged(checkout, second, caplog) == []
    assert move_step.said(places.workspace(checkout), second) == line

    # The Inbox runs again: the next pass moves the questions, and the board's line is gone.
    down.why = None
    moved = down.ran(world.SLUG)
    assert (asked(fake), moved.problems) == ([(world.SLUG, 3)], {})
    assert move_step.said(places.workspace(checkout), moved) is None


# Criterion 8: a send the Inbox refuses.
def test_a_send_that_fails_is_sent_again_with_its_key_at_the_next_pass(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = paged(checkout, fake, tmp_path)
    now = clock.now()
    fake.inbox_runs = False
    one = Pass(checkout, fake, idle(612), now)
    failed = one.ran(world.SLUG)
    (line,) = failed.problems[world.SLUG]
    assert line.startswith(
        f"The questions of {world.SLUG} could not move to the Inbox: "
    )
    assert "does not run" in line
    assert states_of(checkout, ask.id) == ["open"] * 3
    pending = world.ask_of(checkout)
    assert (pending.moved_from != (), pending.receipt) == (True, None)

    fake.inbox_runs = True
    one.ran(world.SLUG)
    assert asked(fake) == [(world.SLUG, 3)]
    sent = fake.messages[0][1]
    assert sent.idempotency_key == pending.idempotency_key


# Criterion 8: a task the pass has no time left for.
def test_a_task_the_pass_has_no_time_for_fails_and_moves_at_the_next_pass(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    paged(checkout, fake, tmp_path)
    now = clock.now()
    late = Pass(checkout, fake, idle(612), now)
    late.left = -1.0
    (line,) = late.ran(world.SLUG).problems[world.SLUG]
    assert line == (
        f"The questions of {world.SLUG} could not move to the Inbox: the pass had no "
        "time left for it, and the next pass tries again"
    )
    assert asked(fake) == []
    late.left = 60.0
    late.ran(world.SLUG)
    assert asked(fake) == [(world.SLUG, 3)]


# Criteria 1 and 3 (should 1 of review 1): a request the session put while the pass ran, before
# the move of its task, moves with the task and waits in the Inbox after the receipt.
def test_a_request_put_while_the_pass_ran_moves_and_waits_in_the_inbox(
    checkout: Path, fake: FakePlannotator
) -> None:
    now = clock.now()
    request = OwnerHold(on="request", line=REQUEST.line, since=now, place="session")
    world.task(checkout, INVOICE, hold=request)
    Pass(checkout, fake, idle(612), now - timedelta(seconds=30)).ran(INVOICE)
    found = tasks.read(checkout / places.STATE, INVOICE).task.asks
    (moved,) = [ask for ask in found if ask.moved_from]
    assert moved.moved_from == ("request",)
    assert states_of(checkout, moved.id, INVOICE) == ["open"]


# Criterion 8 (should 2 of review 1): a send again that fails names its task on the board.
def test_a_send_again_that_fails_names_its_task(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    paged(checkout, fake, tmp_path)
    now = clock.now()
    fake.inbox_runs = False
    Pass(checkout, fake, idle(612), now).ran(world.SLUG)
    (line,) = Pass(checkout, fake, idle(3), now).ran(world.SLUG).problems[world.SLUG]
    assert line.startswith(f"{world.SLUG}: ")
    assert "does not run" in line


# The owner comes back before the Inbox took the move: nothing of it stays in his Inbox.
def test_a_move_the_inbox_did_not_take_is_withdrawn_when_the_owner_is_back(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = paged(checkout, fake, tmp_path)
    now = clock.now()
    fake.inbox_runs = False
    Pass(checkout, fake, idle(612), now).ran(world.SLUG)
    fake.inbox_runs = True
    back = Pass(checkout, fake, idle(3), now)
    mover = back.ran(world.SLUG)
    assert mover.problems == {}
    assert states_of(checkout, ask.id) == ["open"] * 3
    assert ended_of(checkout, ask.id) is None
    # Its key comes back once, and its message, if any, is withdrawn at once.
    assert [fake.states[name] for name in fake.states] == ["superseded"] * 3
    assert back.woke == []


# A read of the Mac that failed moves nothing, and its line is in the log once.
def test_a_failed_read_of_the_mac_moves_nothing_and_logs_once(
    checkout: Path,
    fake: FakePlannotator,
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    ask = paged(checkout, fake, tmp_path)
    now = clock.now()
    why = "/usr/sbin/ioreg -n Root -d1 -a: no session on the console"
    one = Pass(checkout, fake, FakeMac(said=Unread(why=why)), now)
    mover = one.ran(world.SLUG)
    assert (asked(fake), mover.problems) == ([], {})
    assert states_of(checkout, ask.id) == ["open"] * 3
    assert logged(checkout, mover, caplog) == [
        f"lem serve: the read of the Mac failed: {why}"
    ]
    assert logged(checkout, one.ran(world.SLUG), caplog) == []


# A pass with no talk question reads no Mac.
def test_a_task_with_no_question_in_its_session_reads_no_mac(
    checkout: Path, fake: FakePlannotator
) -> None:
    world.inbox_task(checkout)
    one = Pass(checkout, fake, idle(612), clock.now())
    assert one.ran(world.SLUG).moved == []
    assert one.mac.reads == 0


# Criterion 8: the step runs first in the workspace's look, whether or not the Inbox runs, and
# its failure is the look's problem, which the board shows.
def test_the_look_shows_a_move_the_inbox_does_not_take(
    checkout: Path,
    fake: FakePlannotator,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    paged(checkout, fake, tmp_path)
    called = opened_in(checkout, FakeTerminal(), world.SLUG)
    now = clock.now()
    seen = Looked(looks=looks(checkout, world.SLUG), forge=forge.Look())
    monkeypatch.setattr(inbox_workspace.here, "bound", lambda _: called)
    monkeypatch.setattr(inbox_workspace.looking, "current", lambda *_: seen)
    monkeypatch.setattr(snapshot, "live_of", lambda *_: {})
    monkeypatch.setattr(door, "status", lambda: Door(why="not running"))
    away = Away(mac=idle(612), now=now)
    record = inbox_workspace.looked(called.where, now, None, away=away)
    assert record.problem == (
        f"The questions of {world.SLUG} could not move to the Inbox: the owner's Inbox does "
        "not run (not running)"
    )
    assert asked(fake) == []
