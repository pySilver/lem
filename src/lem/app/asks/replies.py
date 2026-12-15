"""The owner's replies in an ask's thread that no `lem ask took` handled
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "His reply when the session that asked is
gone").

A reply counts for each ask whose message comes before it in the thread and which has not handled
it, while a question of the ask still waits; for an ask none of whose questions waits, only when
it is his late answer to it, or his words on a version of the mockup before the next version
(`late_listed.py`): a plain note or a skip after any other such ask is not listed. Each is
listed once, with those asks. The session takes each with `lem ask took SLUG --inbox REPLY_ID`
before it does anything else with those asks. Any text of his is a reply like
any other, but a reply that Lem 0.4.26 took as his word and kept on the task's record
(`Task.heard`), which is never a reply to an ask (`inbox_heard.py`).
"""

from typing import TYPE_CHECKING

from lem.app.asks import inbox_heard, late_listed
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.ports.plannotator import Inbox
    from lem.ports.plannotator_threads import Thread, ThreadMessage
    from lem.records.asks import Ask


type Asks = tuple[Ask, ...]
# The ids of the task's replies that Lem 0.4.26 took as the owner's word (`Task.heard`).
type Heard = tuple[str, ...]
# The author's kind of a message of the owner in a thread.
PERSON = "person"


class Reply(Frozen, frozen=True, kw_only=True):
    """One reply of the owner: its id, its thread, his words, the message it answers, and the
    asks it may answer."""

    id: str
    thread: str
    body: str
    reply_to: str | None = None
    asks: tuple[str, ...]


def comes_after(places: dict[str, int], ask: Ask, index: int) -> bool:
    """Whether the message at `index` of the thread comes after the ask's message."""
    message = ask.receipt.message_id if ask.receipt else ""
    return places.get(message, index) < index


def answering(
    thread: Thread, index: int, asks: Asks, versions: frozenset[str]
) -> tuple[str, ...]:
    """The asks the reply at `index` of the thread comes after, that have not handled it, and
    that wait or that it gives a late answer, or his words on a version of the mockup before the
    next version (`versions`, the messages of the task's versions)."""
    places = {message.id: number for number, message in enumerate(thread.messages)}
    reply = thread.messages[index].id
    before = [ask for ask in asks if comes_after(places, ask, index)]
    return tuple(
        ask.id
        for ask in before
        if reply not in ask.handled and late_listed.owed(thread, ask, reply, versions)
    )


def reply_of(thread: Thread, message: ThreadMessage, asks: tuple[str, ...]) -> Reply:
    """The owner's `message` as a reply to `asks`."""
    return Reply(
        id=message.id,
        thread=thread.thread_id,
        body=message.body,
        reply_to=message.reply_to,
        asks=asks,
    )


def of_thread(thread: Thread, asks: Asks, heard: Heard) -> tuple[Reply, ...]:
    """Each reply of the owner in `thread` that one of `asks` has not handled, but those whose
    ids are in `heard`, the task's replies that Lem 0.4.26 took as his word."""
    found = []
    versions = late_listed.versions_of(asks)
    for index, message in enumerate(thread.messages):
        named = answering(thread, index, asks, versions)
        if named and inbox_heard.answering(message, heard):
            found.append(reply_of(thread, message, named))
    return tuple(found)


def unhandled(inbox: Inbox, asks: Asks, heard: Heard) -> tuple[Reply, ...]:
    """Each reply of the owner to `asks` that no `took` handled, but those in `heard`, one
    read for each thread."""
    threads = dict.fromkeys(ask.receipt.thread_id for ask in asks if ask.receipt)
    return tuple(
        reply
        for thread_id in threads
        for reply in of_thread(
            inbox.thread(thread_id),
            tuple(
                ask
                for ask in asks
                if ask.receipt and ask.receipt.thread_id == thread_id
            ),
            heard,
        )
    )


def owners_after(
    thread: Thread, message: str, heard: Heard
) -> tuple[ThreadMessage, ...]:
    """The owner's messages in `thread` after its message `message`, but those whose ids are in
    `heard`, which Lem 0.4.26 took as his word; none when the thread does not hold that
    message."""
    ids = [one.id for one in thread.messages]
    if message not in ids:
        return ()
    after = thread.messages[ids.index(message) + 1 :]
    return tuple(one for one in after if inbox_heard.answering(one, heard))
