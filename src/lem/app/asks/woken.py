"""The wake of a task's live session for the owner's replies to the asks it did not send, at each
look of Lem's board server (`docs/plans/2026-12-04-questions-on-plannotator.md`, "His reply when
the session that asked is gone").

The server reads the thread of each open ask that the live session did not send (a session that
is gone, or the server), told by the sender's Claude Code id the ask keeps against the live
session's, once for each thread, and wakes the live session once for the owner's replies after
the ask's message that no session was woken for and that no `lem ask took` handled; the ask keeps
their ids (`Ask.woken`). An ask the live session sent costs no call: Plannotator brings his reply
into that session. The wake only tells the session to run `lem ask show`, which lists his
replies; the server records no answer.
"""

from functools import partial
from itertools import chain
from typing import TYPE_CHECKING

from lem.app.decisions.writing import updated
from lem.model.asks import kept

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from pathlib import Path

    from lem.ports.plannotator_messages import Messages
    from lem.ports.plannotator_threads import Thread, ThreadMessage
    from lem.records.asks import Ask
    from lem.records.record import Record

type Found = Mapping[str, tuple[str, ...]]
type Threads = Mapping[str, Thread]
PERSON = "person"


def thread_of(ask: Ask) -> str:
    """The id of the thread the ask went to."""
    return ask.receipt.thread_id if ask.receipt else ""


def new_reply(message: ThreadMessage, done: frozenset[str]) -> bool:
    """Whether `message` is a reply of the owner's that is not in `done`."""
    return message.author.kind == PERSON and message.id not in done


def fresh(threads: Threads, ask: Ask) -> tuple[str, ...]:
    """The owner's replies in the ask's thread of `threads` after the ask's message that no
    session was woken for and that no `lem ask took` handled."""
    thread = threads[thread_of(ask)]
    ids = [message.id for message in thread.messages]
    message = ask.receipt.message_id if ask.receipt else ""
    if message not in ids:
        return ()
    done = frozenset((*ask.woken, *ask.handled))
    after = thread.messages[ids.index(message) + 1 :]
    return tuple(one.id for one in after if new_reply(one, done))


def marked(record: Record, found: Found) -> Record:
    """The record with the replies `found` for each ask kept in its `woken`."""
    for ask in record.task.asks:
        replies = found.get(ask.id)
        if replies:
            record = kept.kept(record, kept.woke(ask, replies))
    return record


def others(record: Record, claude: str) -> tuple[Ask, ...]:
    """The asks of `record` whose questions wait in the Inbox and that the session `claude`
    did not send."""
    sent = kept.read_now(record)
    return tuple(ask for ask in sent if not kept.sent_by(ask, claude))


def found_in(port: Messages, asks: tuple[Ask, ...]) -> Found:
    """The owner's fresh replies to each of `asks`, each thread read once."""
    names = dict.fromkeys(map(thread_of, asks))
    threads = {name: port.thread(name) for name in names}
    replies = {ask.id: fresh(threads, ask) for ask in asks}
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
    found = found_in(port, others(record, claude))
    if not found or not wake():
        return ()
    updated(state, record.task.slug, partial(marked, found=found))
    return tuple(dict.fromkeys(chain.from_iterable(found.values())))
