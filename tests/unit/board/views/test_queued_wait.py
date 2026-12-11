"""What the board says of a queued task while the server holds its turn
(`docs/plans/2026-12-10-queued-task-waits-while-runs-wait.md`, task 2; criterion 1): once the
task before it landed, its panel says that it starts when no checks or test runs wait on this
Mac, and no row says that no session runs it until the server gave its turn."""

from datetime import timedelta

from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.app.sessions.acts import Open, Wake
from lem.board.views import owed, standing
from lem.board.views.panel import head
from lem.board.views.world import Seen
from lem.records.holds import Parked
from lem.records.journal.task import StateNoted
from unit.board.views.small import gone, live, world

QUEUED = "export-notes-in-order"
BEFORE = "gift-note-in-export"
TURN = MOMENT + timedelta(minutes=1)


def queued(*acts: Open | Wake) -> Seen:
    """export-notes-in-order, queued after gift-note-in-export, with no live session, and
    Lem's `acts` on its sessions."""
    task = record(QUEUED, status="queued", after=(BEFORE,))
    return Seen(record=task, session=gone(), acts=acts)


def before(status: str) -> Seen:
    """gift-note-in-export in `status`."""
    return Seen(record=record(BEFORE, status=status), session=gone())


def opened(why: str) -> Open:
    """The open of a session of the queued task, one minute after it was queued, for `why`."""
    return Open(at=TURN, session="S1", name=QUEUED, phase="build", why=why)


def key_text(*tasks: Seen) -> str | None:
    """The key line of the header of the queued task's panel in the world of `tasks`, with its
    rows."""
    seen = world(*tasks)
    task = owed.seen(seen, QUEUED)
    rows = owed.of_task(seen, QUEUED)
    line = head.head(seen, task, rows, standing.standing(task, rows)).key_line
    return None if line is None else line.text


def test_criterion_1_the_panel_says_it_starts_when_no_runs_wait_on_this_mac() -> None:
    assert key_text(before("landed"), queued()) == (
        "It starts when no checks or test runs wait on this Mac"
    )
    assert key_text(before("answered"), queued()) == (
        "It starts when no checks or test runs wait on this Mac"
    )


def test_a_parked_queued_task_says_its_park_not_the_runs_wait() -> None:
    """The server gives no turn to a task with a hold (`board/duties/queue.py`, `turn`): once
    the task before it landed, the key line of a parked one is the park's words."""
    words = "wait for the export redesign"
    task = replace(
        record(
            QUEUED,
            status="queued",
            after=(BEFORE,),
            hold=Parked(since=MOMENT, words=words),
        ),
        journal=(StateNoted(at=MOMENT, status="queued", hold="parked", line=words),),
    )
    parked = Seen(record=task, session=gone())
    assert key_text(before("landed"), parked) == "Wait for the export redesign"


def test_the_panel_names_the_task_before_it_while_that_one_runs() -> None:
    assert key_text(before("building"), queued()) == (
        "It starts after “Gift note in export” ends"
    )


def test_criterion_1_no_session_row_until_the_server_gave_its_turn() -> None:
    """An hour after it was queued, with no session: no row while the server holds the turn,
    nor for a `sync` open; the row once a `queue` open is on record and the session is
    gone."""
    assert owed.of_task(world(before("landed"), queued()), QUEUED) == ()
    assert owed.of_task(world(before("landed"), queued(opened("sync"))), QUEUED) == ()
    found = owed.of_task(world(before("landed"), queued(opened("queue"))), QUEUED)
    assert [(row.kind, row.key) for row in found] == [("session", f"session:{QUEUED}")]


def test_a_queue_wake_before_the_task_was_queued_again_is_no_turn() -> None:
    old = Wake(at=MOMENT - timedelta(minutes=1), session="S1", why="queue")
    assert owed.of_task(world(before("landed"), queued(old)), QUEUED) == ()


def test_the_panel_names_no_runs_wait_once_the_server_gave_its_turn() -> None:
    """The task stays queued while its session, opened for its turn, starts it."""
    task = record(QUEUED, status="queued", after=(BEFORE,))
    started = Seen(record=task, session=live(), acts=(opened("queue"),))
    assert key_text(before("landed"), started) is None
