"""The acts around the one write of the owner's word on a task
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 1; `alone_one.py`).

Before the write, "go alone" and the sweep of "busy" take his replies in the task's threads, as
`lem ask took --inbox` does (`app/asks/took_inbox.py`): an answer he sent before Lem acts is his
answer, also one sent after the word (decision 12 of the task). After it, the withdrawals the
write put due run, and a word said outside the task's live session wakes it with `lem: SLUG
owner`.
"""

from typing import TYPE_CHECKING

from lem.app.asks import due, took_inbox
from lem.app.sessions import log, waking
from lem.app.tasks import release
from lem.model.asks import kept
from lem.model.task import alone_word

if TYPE_CHECKING:
    from datetime import datetime

    from lem.app.sessions.here import Here
    from lem.app.tasks.alone_reach import Reach
    from lem.records.record import Record


def answered(reach: Reach, record: Record) -> tuple[str, ...]:
    """Take the owner's answers in the task's threads, when a question the Inbox took still
    waits: each answer recorded, in one line."""
    if not kept.read_now(record):
        return ()
    checkout = reach.here.where.checkout
    took = took_inbox.took(checkout, record.task.slug, None, reach.inbox)
    return tuple(one.line() for one in took.recorded)


def before(reach: Reach, slug: str, word: alone_word.Word) -> tuple[str, ...]:
    """What runs before the write: the check of the task, the refusal of "go alone" on a task
    whose merge went its way, before anything is read in the Inbox, and the take of the owner's
    answers; each answer taken, in one line."""
    record = release.checked(reach.here.where.state, slug)
    refusal = alone_word.refused(record) if word.said == alone_word.ALONE else None
    if refusal is not None:
        raise refusal
    if word.said == alone_word.WITH_ME:
        return ()
    return answered(reach, record)


def ran(reach: Reach, saved: Record) -> tuple[str, ...]:
    """Run the effects the task's asks owe after the write; each that failed and stays due."""
    if not any(ask.due for ask in saved.task.asks):
        return ()
    return due.ran(reach.here.where.state, saved.task.slug, reach.inbox)


def woken(here: Here, slug: str, now: datetime) -> bool:
    """Wake the task's live session with `lem: SLUG owner`, unless the word was said in it."""
    newest = log.newest_open(log.read(here.folder(slug)))
    if newest is None or log.same(newest.session, here.caller):
        return False
    if not waking.carried(here, slug, now):
        return False
    return waking.wake(here, slug, "owner", None, now).woke
