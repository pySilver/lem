"""A duty of the board server: the wake after a newer Lem lifted a task's hold of a release
(`docs/plans/2026-12-11-owner-refusals-hold-the-task.md`, criterion 8, the owner's O15a: "when a
newer Lem lifts the hold, the board's server wakes the task's session at once").

The read of a record lifts a hold that waits for a release older than the Lem that runs, and puts
a state entry at the hold's own moment (`store/release_wait.py`). For each task that has not
ended, that no hold keeps now, and whose journal holds such an entry, the task's session gets the
line `lem: SLUG lifted` once for its newest lift, and with none alive a session opens, in any
status of the task, `open` too, which the guard does not watch. The session runs
`lem land next SLUG` and takes the step that was refused. The act on record says that the wake
was sent: a `lifted` wake or open strictly after the lift's moment counts for that lift, so the
next look sends nothing more, also after the server starts again. A wake sent after the release
is after the hold's moment; one that shares the second of a later hold is not after that hold's
lift, and counts for it no more.

The guard reads the `lifted` wake as an open (`guard_look.event_of`), so its quiet clock starts
again from it. Nothing happens while the terminal cannot say which sessions live; an open that
the wait for the plan limit holds comes at a later tick (`wakes.aimed`).
"""

from typing import TYPE_CHECKING

from lem.app.sessions import log
from lem.app.sessions.acts import Open, Wake
from lem.board.duties import wakes
from lem.model.task.table import ENDED
from lem.records.journal.task import StateNoted
from lem.store import release_wait, survey

if TYPE_CHECKING:
    from lem.app.sessions.acts import WakeWhy
    from lem.board.duties.context import Duty
    from lem.records.base import Moment
    from lem.records.record import Record

WHY: WakeWhy = "lifted"


def tick(duty: Duty) -> None:
    """Wake the session of each task whose newest lift of a hold of a release no `lifted`
    wake followed yet."""
    records = survey.records(duty.state).readable
    owed = [(record.task.slug, lift_of(record)) for record in records]
    lifts = [(slug, moment) for slug, moment in owed if moment is not None]
    if not lifts or not wakes.known(duty):
        return
    for slug, moment in lifts:
        if not woken_after(duty, slug, moment):
            wakes.woken(duty, slug, WHY)


def lift_of(record: Record) -> Moment | None:
    """The moment of the newest lift of a hold of a release on a task that has not ended and
    that no hold keeps now; None for any other task."""
    task = record.task
    if task.status in ENDED or task.hold is not None:
        return None
    lifts = [
        entry.at
        for entry in record.journal
        if isinstance(entry, StateNoted) and entry.line == release_wait.LINE
    ]
    return lifts[-1] if lifts else None


def woken_after(duty: Duty, slug: str, moment: Moment) -> bool:
    """Whether a `lifted` wake or open of the task's session is on record strictly after
    `moment`."""
    acts = log.read(duty.here.folder(slug))
    reached = (act for act in acts if isinstance(act, Open | Wake))
    moments = (act.at for act in reached if act.why == WHY)
    return any(at > moment for at in moments)
