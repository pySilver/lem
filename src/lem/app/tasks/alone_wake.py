"""The wake after the owner's word on a task (`alone_one.py`).

A word said outside the task's live session wakes it with `lem: SLUG owner`
(`alone_unanswered.woke`), and a wake that gives no answer is said on the word (`unwoken`).
His "go alone" on a task that went alone and waits at its plan (`planned`) with no stop after it
wakes its session, or opens one when none carries it, as the owner's build does
(`stages/start.md`, "His word to build"): nothing else builds the task
(`docs/plans/2026-12-06-later-go-alone-runs-to-a-pull-request.md`, review 1, finding 1). So does
a "go alone" that wrote nothing, being not newer than the task's own word: a fault of the
terminal after the write that cleared the stop leaves the task with no stop and no session, and
the same word run again, or a newer one, then opens it (the landing's review 1, finding 1).

That fault (agterm gives no answer, or no list of its sessions) stops no take of his words, as in
`app/sessions/owner_wake.py`: it goes on record as a `Missed` act of the task's newest session,
which the board's server sends again while a live session carries the task, and the word is no
wake (the landing's review 2, finding 1). A failed open has no live session to send it to, so
there the same word again opens it, as above.
"""

from typing import TYPE_CHECKING

from lem.app.sessions import log, owner_wake, seen, waking
from lem.app.tasks import alone_unanswered
from lem.model.task import alone_word
from lem.ports.faults import Unanswered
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
    was said in the task's own session; a wake or an open the terminal did not take goes on
    record as `Missed` for the task's newest session, and is none, with the terminal's words
    (`unwoken`)."""
    newest = log.newest_open(log.read(here.folder(slug)))
    if newest is not None and log.same(newest.session, here.caller):
        return Roused()
    try:
        made = waking.wake(here, slug, owner_wake.WHY, None, now)
    except (Unanswered, seen.Unlisted) as error:
        if newest is not None:
            owner_wake.missed(here, slug, newest.session, error, now)
        return Roused(unwoken=str(error))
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
