"""A duty of the board server: the wake for the owner's word that the terminal did not take, sent
again (`docs/plans/2026-12-06-his-inbox-words-always-answered.md`, task 3).

A word of his ("go alone", "with me", the sweep of "busy") wakes the task's live session with
`lem: SLUG owner`. When agterm does not take that line, the take of his words goes on and puts a
`Missed` line in the task's file of session acts (`app/sessions/owner_wake.py`, `woken`). At each
tick this duty wakes each task that did not end whose newest `Missed` line has no `Open` or `Wake`
line after it, while a live session carries the task, through `wakes.woken` with the why `owner`:
a wake that fails again waits `memory.RETRY` and goes to the server's log, as every wake of the
server does. A wake on record after the miss, of any why, reached the session after it, and a
session opened after it reads the task's files at its start, so either ends the miss.

The duty reads the order of the lines and never their moments: `clock.now` keeps whole seconds,
so a wake in the second of the miss would hide it. The proof that a wake is due is the miss on
record, not the task's `mode_since`, which a wake of another word may follow and "busy" never
writes. With no task whose miss waits, the duty asks agterm nothing.
"""

from typing import TYPE_CHECKING

from lem.app.sessions import log, seen
from lem.app.sessions.acts import Missed, Open, Wake
from lem.board.duties import wakes
from lem.model.task.table import ENDED
from lem.store import survey

if TYPE_CHECKING:
    from lem.app.sessions.acts import Act, WakeWhy
    from lem.board.duties.context import Duty

WHY: WakeWhy = "owner"


def tick(duty: Duty) -> None:
    """Wake each task whose newest miss has no open or wake after it, while a live session
    carries the task."""
    owed = waiting(duty)
    if not owed or not wakes.known(duty):
        return
    look = seen.look(duty.here)
    for slug, opened in owed:
        if look.carries(opened, duty.now) is not None:
            wakes.woken(duty, slug, WHY)


def waiting(duty: Duty) -> list[tuple[str, Open]]:
    """Each task that did not end and whose miss waits, with its newest session."""
    found: list[tuple[str, Open]] = []
    for record in survey.records(duty.state).readable:
        slug = record.task.slug
        if record.task.status in ENDED:
            continue
        opened = due(log.read(duty.here.folder(slug)))
        if opened is not None:
            found.append((slug, opened))
    return found


def due(acts: tuple[Act, ...]) -> Open | None:
    """The task's newest session, when the newest `Missed` line of its acts has no `Open` or
    `Wake` line after it, by the order of the lines; else None."""
    for act in reversed(acts):
        if isinstance(act, Open | Wake):
            return None
        if isinstance(act, Missed):
            return log.newest_open(acts)
    return None
