"""Whether a queued task may get its session now: a task queued after others waits until each
of them landed or was answered; a dropped one leaves it queued for the owner's word, which
starts it or drops it (`session.queued_behind` on `main`), but in a task that runs without
him: once each task it waits for was dropped, its session opens and decides
(`decide_dropped.py`). A feature, which a part names, gets its session for a sync while it waits
for its parts (`board/duties/sync.py`). A queued task that has a session is no start when that
session, whose plugin folder an update removed, hands it over (`passes`, the why `update`): the
fresh session takes its place (the plan hooks-hold-after-the-keg-of-the-old-release-is-gone,
decision 9)."""

from typing import TYPE_CHECKING

from lem.app.sessions import log
from lem.kernel.errors import Refusal
from lem.model.task import behind as dependencies
from lem.model.task import sync
from lem.store import survey, tasks

# The open of a feature for its sync, before the turn of its end.
SYNC = "sync"
# The hand-over of a session whose plugin folder an update removed.
UPDATE = "update"

if TYPE_CHECKING:
    from lem.app.sessions.here import Here
    from lem.records.record import Record
    from lem.records.task import Task


def record_of(here: Here, slug: str) -> Record | None:
    """The dependency's record, or None when it does not read."""
    try:
        return tasks.read(here.where.state, slug)
    except Refusal:
        return None


def behind(here: Here, task: Task) -> None:
    """Refuse a queued task one of whose `after` tasks has not landed or been answered, or is
    not on record, a dropped one first: only the owner's word starts it then
    (`session.queued_behind` on `main`); but not a task that runs without him and waits for
    dropped tasks only, whose session decides them (`decide_dropped.py`)."""
    if task.status != "queued":
        return
    records = (record_of(here, slug) for slug in task.after)
    found = tuple(record for record in records if record is not None)
    refused = dependencies.session_refusal(task, found)
    if refused is not None:
        start = dependencies.word(task.slug)
        raise Refusal(
            "queued-after", refused.why, f"the owner's word starts it now: {start}"
        )


def passes(here: Here, task: Task, why: str, replacing: str | None) -> bool:
    """Whether the open waits for no turn: a feature's sync (`syncs`), or the hand-over under
    `update` that replaces the session that carries the task (`log.carrier`)."""
    if why != UPDATE:
        return syncs(here, task, why)
    newest = log.carrier(log.read(here.folder(task.slug)))
    return newest is not None and log.same(newest.session, replacing)


def syncs(here: Here, task: Task, why: str) -> bool:
    """Whether the open is a feature's sync, which waits for no turn: its why is `sync`, and
    a part names the task."""
    if why != SYNC:
        return False
    every = survey.records(here.where.state).readable
    return sync.named(task.slug, (one.task for one in every))
