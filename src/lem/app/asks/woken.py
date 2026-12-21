"""The wake of a task's live session for the owner's replies to the asks it did not send, at each
look of Lem's board server.

The server reads the thread of each sent ask that the live session did not send (a session that
is gone, or the server), told by the sender's name the ask keeps (a Claude Code id, or a
Codex thread's) against the live session's, once for each thread, and wakes the live session
once for the owner's replies after the ask's message that no session was woken for and that
no `lem ask took` handled; the ask keeps their ids (`Ask.woken`). For an ask none of whose
questions waits, only his late answer to it wakes the session, by the rule of `lem ask show`
(`late_listed.owed`), never a plain note. An ask the live
session sent costs no call: Plannotator brings his reply into that session. The wake only tells
the session to run `lem ask show`, which lists his replies; the server records no answer of a
task whose session lives (`carried.py`).
"""

from functools import partial
from itertools import chain
from typing import TYPE_CHECKING

from lem.app.asks import late_listed, replies
from lem.app.decisions.writing import updated
from lem.app.tasks import again_file
from lem.model.asks import kept

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from pathlib import Path

    from lem.ports.plannotator_messages import Messages
    from lem.ports.plannotator_threads import Thread
    from lem.records.asks import Ask
    from lem.records.record import Record

type Found = Mapping[str, tuple[str, ...]]
type Threads = Mapping[str, Thread]


def thread_of(ask: Ask) -> str:
    """The id of the thread the ask went to."""
    return ask.receipt.thread_id if ask.receipt else ""


def fresh(
    threads: Threads,
    ask: Ask,
    heard: replies.Heard,
    again: replies.Again = replies.NO_AGAIN,
) -> tuple[str, ...]:
    """The owner's replies in the ask's thread of `threads` after the ask's message that no
    session was woken for, that no `lem ask took` handled, that Lem 0.4.26 did not take as his
    word (`heard`), that answer not only the start again's questions (`again`), and that a take
    owes the ask: for an ask that no longer waits, only his late answers (`late_listed.owed`)."""
    message = ask.receipt.message_id if ask.receipt else ""
    done = frozenset((*ask.woken, *ask.handled))
    thread = threads[thread_of(ask)]
    after = replies.owners_after(thread, message, heard, again)
    return tuple(
        one.id
        for one in after
        if one.id not in done and late_listed.owed(thread, ask, one.id)
    )


def marked(record: Record, found: Found) -> Record:
    """The record with the replies `found` for each ask kept in its `woken`."""
    for ask in record.task.asks:
        replies = found.get(ask.id)
        if replies:
            record = kept.kept(record, kept.woke(ask, replies))
    return record


def others(record: Record, claude: str) -> tuple[Ask, ...]:
    """The asks of `record` the Inbox took that the session `claude` did not send."""
    sent = late_listed.sent(record)
    return tuple(ask for ask in sent if not kept.sent_by(ask, claude))


def found_in(
    port: Messages,
    asks: tuple[Ask, ...],
    heard: replies.Heard,
    again: replies.Again = replies.NO_AGAIN,
) -> Found:
    """The owner's fresh replies to each of `asks`, but those in `heard` and his replies to the
    questions of the start again alone (`again`), each thread read once."""
    names = dict.fromkeys(map(thread_of, asks))
    threads = {name: port.thread(name) for name in names}
    replies = {ask.id: fresh(threads, ask, heard, again) for ask in asks}
    return {name: ids for name, ids in replies.items() if ids}


def woken(
    port: Messages,
    state: Path,
    record: Record,
    claude: str,
    wake: Callable[[], bool],
) -> tuple[str, ...]:
    """For a task whose live session is `claude`: wake it once for the owner's replies to the
    asks it did not send, and keep their ids in each ask; the ids it woke the session for."""
    again = again_file.questions(state, record.task.slug)
    found = found_in(port, others(record, claude), record.task.heard, again)
    if not found or not wake():
        return ()
    updated(state, record.task.slug, partial(marked, found=found))
    return tuple(dict.fromkeys(chain.from_iterable(found.values())))
