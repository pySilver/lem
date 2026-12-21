"""The task's threads in the Inbox as `lem ask took --inbox` reads them: each sent ask with its
message, the owner's replies after an ask's message that no `took` handled, and his own words
in them. The replies are those `lem ask show` lists, by the same rule (`replies.of_thread`):
every reply after the message of an ask that waits, and, after an ask none of whose questions
waits, only his late answer to it (`late_listed.owed`), so his own words in that answer reach
the session, and a plain note after such an ask is no reply to it. The criteria's ask that no
longer waits takes no reply. The task's threads are those its asks' receipts name and those of
the Inbox's list whose name is its slug (`inbox_words.ids_of`, one list call), so a reply under
a message of the server's that no ask names is found too. Each thread is read once
(`read_thread`, `format: "full"`). The reply the session names must be a message of the owner
in one of them; a read that names none reads them all. Skip replies already taken as his word
(`Task.heard`). The board's server gives the same read the threads it read itself
(`of_threads`, `ended_take.py`).
"""

from typing import TYPE_CHECKING

from lem.app.asks import inbox as inboxes
from lem.app.asks import inbox_read, inbox_words, replies
from lem.app.asks.took_out import Note, notes_of
from lem.kernel.errors import Refusal
from lem.ports.plannotator_threads import Thread, ThreadMessage
from lem.records.asks import Ask
from lem.records.base import Frozen, Moment

if TYPE_CHECKING:
    from lem.ports.plannotator import Plannotator
    from lem.records.record import Record

type Replies = tuple[replies.Reply, ...]
# The moment the Inbox took each message of the task's threads, by its id.
type Dates = dict[str, Moment]
# The task's threads, each by its id.
type Threads = dict[str, Thread]


class ThreadsRead(Frozen, frozen=True, kw_only=True):
    """Each sent ask with its message, the owner's replies no `took` handled, his own words in
    them, in their order, and the moment the Inbox took each message of the task's threads
    (`created_at`), by its id."""

    messages: tuple[tuple[Ask, ThreadMessage], ...]
    unhandled: Replies
    notes: tuple[Note, ...]
    taken_at: Dates


def named(threads: Threads, reply_id: str, slug: str) -> None:
    """Refuse a reply that is no message of the owner in a thread of the task."""
    people = {
        one.id
        for thread in threads.values()
        for one in thread.messages
        if one.author.kind == replies.PERSON
    }
    if reply_id not in people:
        raise Refusal(
            "no-reply",
            f"{reply_id} is no reply of the owner in a thread of {slug}",
            f"lem ask show {slug} lists his replies by their ids",
        )


def messages_of(
    threads: Threads, asks: tuple[Ask, ...]
) -> tuple[tuple[Ask, ThreadMessage], ...]:
    """Each sent ask with its message, when its thread still holds it."""
    by_id = {one.id: one for thread in threads.values() for one in thread.messages}
    found = (
        (ask, by_id.get(ask.receipt.message_id if ask.receipt else "")) for ask in asks
    )
    return tuple((ask, message) for ask, message in found if message is not None)


def unhandled_of(
    threads: Threads,
    asks: tuple[Ask, ...],
    heard: replies.Heard,
    again: replies.Again = replies.NO_AGAIN,
) -> Replies:
    """Each reply of the owner after the message of one of the sent asks `asks` that it has not
    handled, while a question of that ask waits, or as his late answer to an ask none of whose
    questions waits and which is not the criteria's (`late_listed.owed`, the rule `lem ask
    show` reads too), but those in `heard`, which Lem 0.4.26 took as his word, and his replies
    to the questions of the start again alone (`again`), thread by thread in their order."""
    found: list[replies.Reply] = []
    for thread_id, thread in threads.items():
        mine = tuple(
            ask for ask in asks if ask.receipt and ask.receipt.thread_id == thread_id
        )
        found.extend(replies.of_thread(thread, mine, heard, again))
    return tuple(found)


def reply_notes(reply: replies.Reply) -> tuple[Note, ...]:
    """His own words in the reply `reply`, as its note."""
    return notes_of((inbox_read.own_words(reply.body),), reply=reply.id)


def read(
    record: Record,
    reply_id: str | None,
    plannotator: Plannotator,
    again: replies.Again = replies.NO_AGAIN,
) -> ThreadsRead:
    """The task's threads after the owner's reply `reply_id`, or every reply with none named,
    but his replies to the questions of the start again alone (`again`); refused with no Inbox
    that runs, or for a reply that is not his in them."""
    inboxes.running(plannotator)
    threads = inbox_words.threads_of(record, plannotator)
    if reply_id is not None:
        named(threads, reply_id, record.task.slug)
    return of_threads(record, threads, again)


def of_threads(
    record: Record, threads: Threads, again: replies.Again = replies.NO_AGAIN
) -> ThreadsRead:
    """The sent asks of `record` with their messages, and every reply of the owner after them
    but his replies to the start again's questions alone (`again`), from the task's threads
    `threads`, already read."""
    sent = tuple(ask for ask in record.task.asks if ask.receipt)
    unhandled = unhandled_of(threads, sent, record.task.heard, again)
    notes = tuple(note for reply in unhandled for note in reply_notes(reply))
    return ThreadsRead(
        messages=messages_of(threads, sent),
        unhandled=unhandled,
        notes=notes,
        taken_at={
            one.id: one.created_at
            for thread in threads.values()
            for one in thread.messages
        },
    )
