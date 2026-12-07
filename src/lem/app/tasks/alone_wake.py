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

That fault (agterm gives no answer, or no list of its sessions), or a refusal of the open (no
workspace of agterm to open it in), stops no take of his words, as in
`app/sessions/owner_wake.py`: it goes on record as a `Missed` act of the task's newest session,
which the board's server sends again while a live session carries the task, and the word is no
wake (the landing's review 2, finding 1, and review 3, finding 1). A failed open has no live
session to send it to, so the word's result keeps why no session took it (`Roused.stranded`),
for the owner's line to say so (review 3, finding 2), and, for a refusal, its fix
(`Roused.stranded_fix`): a refusal comes again on the same facts, so the line gives its step
that works. A fault of the terminal (`Unanswered`) and no list of agterm's sessions
(`app/sessions/seen.py`, `Unlisted`, whose own fix names a command he did not run) may pass, so
after them the line says that the same word again opens one, as above
(`docs/plans/2026-12-07-no-workspace-refusal-says-the-truth.md`, decision 2).
"""

from typing import TYPE_CHECKING

from lem.app.sessions import log, owner_wake, seen, waking
from lem.app.tasks import alone_unanswered
from lem.kernel.errors import Refusal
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
    its wake gave no answer, when it gave none (`unwoken`), whether a session was opened for it,
    and, when Lem could not wake or open one and saw no live session to send the missed wake to
    again, the words of the terminal or of the refusal (`stranded`), with the refusal's fix
    (`stranded_fix`, none for a fault of the terminal or for no list of its sessions)."""

    woke: bool = False
    unwoken: str | None = None
    opened: bool = False
    stranded: str | None = None
    stranded_fix: str | None = None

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
    was said in the task's own session; a wake or an open the terminal did not take, or an open
    it refused, is none, with the terminal's or the refusal's words (`unwoken`, `stranded`)."""
    newest = log.newest_open(log.read(here.folder(slug)))
    session = None if newest is None else newest.session
    if session is not None and log.same(session, here.caller):
        return Roused()
    try:
        live = waking.carried(here, slug, now)
    except (Unanswered, Refusal) as error:
        return stranded(here, (slug, session), error, now, live=False)
    try:
        made = waking.wake(here, slug, owner_wake.WHY, None, now)
    except (Unanswered, Refusal) as error:
        return stranded(here, (slug, session), error, now, live=live)
    return Roused(woke=made.woke, opened=made.opened)


def stranded(
    here: Here,
    task: tuple[str, str | None],
    error: Exception,
    now: datetime,
    *,
    live: bool,
) -> Roused:
    """A wake or an open that did not happen, for the task and its newest session (`task`): on
    record as `Missed` for that session, which the board's server sends again while a live
    session carries the task; with no live session seen first (`live`), no duty opens one, and
    the terminal's or the refusal's words go into the result as `stranded`, with a refusal's fix,
    but `Unlisted`'s, as `stranded_fix`; they go in as `unwoken` in both cases."""
    slug, session = task
    if session is not None:
        owner_wake.missed(here, slug, session, error, now)
    said = str(error)
    if live:
        return Roused(unwoken=said)
    fix = (
        error.fix
        if isinstance(error, Refusal) and not isinstance(error, seen.Unlisted)
        else None
    )
    return Roused(unwoken=said, stranded=said, stranded_fix=fix)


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
