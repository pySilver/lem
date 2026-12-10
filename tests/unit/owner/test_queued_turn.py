"""The app's look at a queued task reads whether the board's server gave its turn
(`docs/plans/2026-12-10-queued-task-waits-while-runs-wait.md`, task 2; criterion 1): `lem
waiting` and the Inbox list no row that no session runs it while the server holds the turn,
and list it once a `queue` open is on record and the session is gone."""

from datetime import timedelta
from typing import TYPE_CHECKING

from fakes.records import MOMENT
from lem.app.owner import forge, looking
from lem.app.sessions import log
from lem.app.sessions.acts import Open
from lem.model.owner import waiting
from lem.model.owner.looks import Look, MergeBasis, Session
from lem.store import tasks
from unit.sessions.world import here_of, made

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.sessions.here import Here

QUEUED = "export-notes-in-order"
BEFORE = "gift-note-in-export"
NOW = MOMENT + timedelta(hours=1)


def keys(here: Here) -> list[str]:
    """The keys of the rows of what waits, with the queued task's session gone for an hour."""
    landed = Look(record=tasks.read(here.where.state, BEFORE))
    record = tasks.read(here.where.state, QUEUED)
    gone = Session(live=False, since=MOMENT)
    look = looking.look_of(here, record, gone, forge.Look(), MergeBasis())
    return [row.key for row in waiting.rows((landed, look), now=NOW)]


def test_criterion_1_no_session_row_until_a_queue_open_is_on_record(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    made(here, BEFORE, status="landed")
    made(here, QUEUED, status="queued", after=(BEFORE,))
    assert keys(here) == []
    turn = Open(
        at=MOMENT + timedelta(minutes=1),
        session="S1",
        name=QUEUED,
        phase="build",
        why="queue",
    )
    log.append(here.folder(QUEUED), turn)
    assert keys(here) == [f"session:{QUEUED}"]
