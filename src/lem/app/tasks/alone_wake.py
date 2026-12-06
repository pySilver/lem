"""The wake after the one write of the owner's word on a task (`alone_one.py`).

A word said outside the task's live session wakes it with `lem: SLUG owner` (`alone_acts.woken`).
A word that cleared the stop of a task that waits at its plan (`planned`) opens its session when
none carries it, as the owner's build does (`stages/start.md`, "His word to build"): nothing else
builds the task (`docs/plans/2026-12-06-later-go-alone-runs-to-a-pull-request.md`, review 1,
finding 1).
"""

from typing import TYPE_CHECKING

from lem.app.sessions import log, waking
from lem.app.tasks import alone_acts
from lem.records.base import Frozen

if TYPE_CHECKING:
    from datetime import datetime

    from lem.app.sessions.here import Here
    from lem.model.task import alone_word
    from lem.records.record import Record


class Roused(Frozen, frozen=True, kw_only=True):
    """The wake after the write: whether the task's live session got `lem: SLUG owner`, why
    its wake gave no answer, when it gave none (`unwoken`), and whether a session was opened for
    it."""

    woke: bool = False
    unwoken: str | None = None
    opened: bool = False


def roused(here: Here, saved: Record, stop: alone_word.Stop, now: datetime) -> Roused:
    """After the write `saved`: the task's live session woken, unless the word was said in
    it; and when the word cleared the stop of a task that waits at its plan, a session opened
    when none carries it."""
    slug = saved.task.slug
    if not (stop.cleared and saved.task.status == "planned"):
        woke, unwoken = alone_acts.woken(here, slug, now)
        return Roused(woke=woke, unwoken=unwoken)
    newest = log.newest_open(log.read(here.folder(slug)))
    if newest is not None and log.same(newest.session, here.caller):
        return Roused()
    made = waking.wake(here, slug, "owner", None, now)
    return Roused(woke=made.woke, opened=made.opened)
