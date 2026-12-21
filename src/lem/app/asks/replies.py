"""The owner's replies in an ask's thread that no `lem ask took` handled.

A reply counts for each ask whose message comes before it in the thread and which has not
handled it, while a question of the ask still waits; for an ask none of whose questions waits,
only when it is his late answer to it (`late_listed.py`): a plain note or a skip after such an
ask is not listed. Each is listed once, with those asks. The session takes each with `lem ask
took SLUG --inbox REPLY_ID` before it does anything else with those asks. Any text of his is a
reply like any other, but a reply that Lem 0.4.26 took as his word and kept on the task's
record (`Task.heard`), which is never a reply to an ask (`inbox_heard.py`), and a reply that
answers the questions of the start again alone, whose own path carries it
(`app/tasks/again_picks.py`).
"""

from typing import TYPE_CHECKING, Protocol

from lem.app.asks import inbox_heard, late_listed
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Sequence

    from lem.ports.plannotator import Inbox
    from lem.ports.plannotator_threads import Thread, ThreadMessage
    from lem.records.asks import Ask


type Asks = tuple[Ask, ...]
# The ids of the task's replies that Lem 0.4.26 took as the owner's word (`Task.heard`).
type Heard = tuple[str, ...]
# The messages of the questions of the task's start again (`app/tasks/again_file.questions`).
type Again = frozenset[str]
# No question of the start again, for a reader whose caller names none.
NO_AGAIN: Again = frozenset()
# The author's kind of a message of the owner in a thread.
PERSON = "person"


class Block(Protocol):
    """A question block of a message, with the reply that sent his answer on it."""

    @property
    def sent_reply_id(self) -> str | None:
        """The reply that sent his answer on the block, or None."""


class Said(Protocol):
    """A message of a thread as each reader of it decodes it."""

    @property
    def id(self) -> str:
        """The message's id."""

    @property
    def reply_to(self) -> str | None:
        """The message it answers."""

    @property
    def questions(self) -> Sequence[Block]:
        """Its question blocks."""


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


def picks_on(messages: Sequence[Said], again: Again) -> frozenset[str]:
    """The owner's replies among `messages` to a question of the start again alone (`again`,
    their ids): each that sent answers on its blocks and on no block of another message, and
    each that sent no answer and whose `reply_to` is one of them."""
    sent = answers_of(messages, again)
    replied = {one.id for one in messages if one.reply_to in again}
    alone = {reply for reply, own in sent.items() if own}
    return frozenset(alone | (replied - sent.keys()))


def answers_of(messages: Sequence[Said], again: Again) -> dict[str, bool]:
    """Each reply that sent an answer on a block of `messages`, with whether every block it
    answered is of a question of the start again (`again`)."""
    sent: dict[str, bool] = {}
    for message in messages:
        for block in message.questions:
            reply = block.sent_reply_id
            if reply:
                sent[reply] = sent.get(reply, True) and message.id in again
    return sent


def of_thread(
    thread: Thread, asks: Asks, heard: Heard, again: Again = NO_AGAIN
) -> tuple[Reply, ...]:
    """Each reply of the owner in `thread` that one of `asks` has not handled, but those whose
    ids are in `heard`, the task's replies that Lem 0.4.26 took as his word, and his replies
    that answer the questions of the start again (`again`) alone (`picks_on`), which only its
    own path carries (`again_picks`)."""
    skipped = picks_on(thread.messages, again)
    found = []
    for index, message in enumerate(thread.messages):
        named = answering(thread, index, asks)
        if (
            named
            and inbox_heard.answering(message, heard)
            and message.id not in skipped
        ):
            found.append(reply_of(thread, message, named))
    return tuple(found)


def unhandled(
    inbox: Inbox, asks: Asks, heard: Heard, again: Again = NO_AGAIN
) -> tuple[Reply, ...]:
    """Each reply of the owner to `asks` that no `took` handled, but those in `heard` and his
    replies to the questions of the start again alone (`again`), one read for each thread."""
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
            again,
        )
    )


def owners_after(
    thread: Thread, message: str, heard: Heard, again: Again = NO_AGAIN
) -> tuple[ThreadMessage, ...]:
    """The owner's messages in `thread` after its message `message`, but those whose ids are in
    `heard`, which Lem 0.4.26 took as his word, and his replies to a question of the start
    again (`again`); none when the thread does not hold that message."""
    ids = [one.id for one in thread.messages]
    if message not in ids:
        return ()
    skipped = picks_on(thread.messages, again)
    after = thread.messages[ids.index(message) + 1 :]
    return tuple(
        one
        for one in after
        if inbox_heard.answering(one, heard) and one.id not in skipped
    )
