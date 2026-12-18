"""Wake an unfinished task once after a newer Lem lifts a release hold (`store/release_wait.py`).
With no other hold, wake or open its session even in `open`, where the guard does not look. The
session takes the refused step again.

Count only a `lifted` wake or open strictly after the newest lift. The lift keeps the hold's
moment, so a wake in the same second as a later hold cannot answer it. The record survives a
restart and resets the guard's quiet clock. Wait for another tick if sessions cannot be listed
or the plan limit holds an open.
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
