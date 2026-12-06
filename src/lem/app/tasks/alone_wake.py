"""The wake after the owner's word on a task (`alone_one.py`).

A word said outside the task's live session wakes it with `lem: SLUG owner`
(`alone_unanswered.woke`), and a wake that gives no answer is said on the word (`unwoken`).
His "go alone" on a task that went alone and waits at its plan (`planned`) with no stop after it
wakes its session, or opens one when none carries it, as the owner's build does
(`stages/start.md`, "His word to build"): nothing else builds the task
(`docs/plans/2026-12-06-later-go-alone-runs-to-a-pull-request.md`, review 1, finding 1). So does
a "go alone" that wrote nothing, being not newer than the task's own word: a fault of the
terminal after the write that cleared the stop (agterm gave no list of its sessions) leaves the
task with no stop and no session, and the same word run again, or a newer one, then opens it
(the landing's review 1, finding 1).
"""

from typing import TYPE_CHECKING

from lem.app.sessions import log, waking
from lem.app.tasks import alone_unanswered
from lem.model.task import alone_word
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import datetime

    from lem.app.sessions.here import Here
    from lem.records.record import Record
    from lem.records.task import Task

PLANNED = "planned"
# The wake after a write that changed the task, on the record it saved (`roused`).
type Rouse = Callable[[Record], Roused]


class Roused(Frozen, frozen=True, kw_only=True):
    """The wake after the word: whether the task's live session got `lem: SLUG owner`, why
    its wake gave no answer, when it gave none (`unwoken`), and whether a session was opened for
    it."""

    woke: bool = False
    unwoken: str | None = None
    opened: bool = False

    @classmethod
    def rung(cls, wake: alone_unanswered.Wake) -> Roused:
        """The wake of the task's live session (`alone_unanswered.woke`): whether it got the
        line, and why not."""
        woke, unwoken = wake
        return cls(woke=woke, unwoken=unwoken)


def waits(task: Task, word: alone_word.Word) -> bool:
    """Whether the word is "go alone" on a task that went alone and waits at its plan with no
    stop after it, which nothing but its session builds."""
    return (
        word.said == alone_word.ALONE
        and task.mode == alone_word.ALONE
        and task.status == PLANNED
        and not task.plan_only
    )


def built(here: Here, slug: str, now: datetime) -> Roused:
    """The task's live session woken, or a session opened when none carries it, unless the word
    was said in the task's own session."""
    newest = log.newest_open(log.read(here.folder(slug)))
    if newest is not None and log.same(newest.session, here.caller):
        return Roused()
    made = waking.wake(here, slug, "owner", None, now)
    return Roused(woke=made.woke, opened=made.opened)


def roused(here: Here, saved: Record, word: alone_word.Word, now: datetime) -> Roused:
    """After the write `saved`: the session of a task that waits at its plan with no stop woken
    or opened (`built`); otherwise the task's live session woken, unless the word was said in
    it."""
    slug = saved.task.slug
    if waits(saved.task, word):
        return built(here, slug, now)
    return Roused.rung(alone_unanswered.woke(here, slug, now))


def unwritten(
    here: Here, read: Record, word: alone_word.Word, now: datetime, *, wakes: bool
) -> Roused:
    """After a word that wrote nothing, on the record as it was read (`read`): with `wakes` (a
    newer sweep of "busy" that wakes, `alone_one.gone`), the task's live session woken unless
    the word was said in it; the session of a task that waits at its plan with no stop woken or
    opened (`built`); nothing otherwise."""
    slug = read.task.slug
    if wakes:
        return Roused.rung(alone_unanswered.woke(here, slug, now))
    if waits(read.task, word):
        return built(here, slug, now)
    return Roused()
