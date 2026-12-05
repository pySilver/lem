"""The owner's replies in an ask's thread that no `lem ask took` handled
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "His reply when the session that asked is
gone").

A reply counts for each ask whose message comes before it in the thread and which has not handled
it, while a question of the ask still waits; for an ask none of whose questions waits, only when
it is his late answer to it (`late_listed.py`): a plain note or a skip after such an ask is not
listed. Each is listed once, with those asks. The session takes each with `lem ask took SLUG
--inbox REPLY_ID` before it does anything else with those asks. A reply whose whole text is one
of the owner's five words ("go alone", "with me", "busy", ...) is his word, which
`app/owner/heard.py` takes, and never a reply to an ask (`inbox_heard.py`).
"""

from typing import TYPE_CHECKING

from lem.app.asks import inbox_heard, late_listed
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.ports.plannotator import Inbox
    from lem.ports.plannotator_threads import Thread, ThreadMessage
    from lem.records.asks import Ask


type Asks = tuple[Ask, ...]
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


def answering(thread: Thread, index: int, asks: Asks) -> tuple[str, ...]:
    """The asks the reply at `index` of the thread comes after, that have not handled it, and
    that wait or that it gives a late answer."""
    places = {message.id: number for number, message in enumerate(thread.messages)}
    reply = thread.messages[index].id
    before = [ask for ask in asks if comes_after(places, ask, index)]
    return tuple(
        ask.id
        for ask in before
        if reply not in ask.handled and late_listed.owed(thread, ask, reply)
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


def of_thread(thread: Thread, asks: Asks) -> tuple[Reply, ...]:
    """Each reply of the owner in `thread` that one of `asks` has not handled."""
    found = []
    for index, message in enumerate(thread.messages):
        named = answering(thread, index, asks)
        if named and inbox_heard.answering(message):
            found.append(reply_of(thread, message, named))
    return tuple(found)


def unhandled(inbox: Inbox, asks: Asks) -> tuple[Reply, ...]:
    """Each reply of the owner to `asks` that no `took` handled, one read for each thread."""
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
        )
    )


def owners_after(thread: Thread, message: str) -> tuple[ThreadMessage, ...]:
    """The owner's messages in `thread` after its message `message`, but his words; none when
    the thread does not hold that message."""
    ids = [one.id for one in thread.messages]
    if message not in ids:
        return ()
    after = thread.messages[ids.index(message) + 1 :]
    return tuple(filter(inbox_heard.answering, after))
