"""The one line of a seat's block, whose one place is the board's server's message in the owner's
Inbox (`docs/plans/2026-12-05-one-question-one-place.md`, criterion 4): what blocks the task, the
board's address of the task's thread, and that he may type his answer in the session."""

from typing import TYPE_CHECKING

from lem.cli import thread
from lem.model.owner import inbox_line
from lem.records.holds import Blocked
from lem.store import tasks

if TYPE_CHECKING:
    from lem.app.sessions.seat_lines import Decision
    from lem.store.places import Workspace


def line_of(space: Workspace, decided: Decision) -> str | None:
    """The line of the block the decision wrote, or None: a stand-in took the seat, or the
    task waits for the owner already, whose hold stays."""
    hold = tasks.read(space.state, decided.task).task.hold
    if not decided.blocked or not isinstance(hold, Blocked):
        return None
    link = thread.link(space, decided.task)
    return inbox_line.line(f"Blocked: {decided.say}", decided.task, link)
