"""The owner's replies to the questions of a task's start again, read in the task's thread of
his Inbox: the one path that carries them to the task's own session, since the other readers of
the thread skip them (`app/asks/replies.py:picks_on`).

A pick is the reply that sent his answer on the question block of an ask of `again.json`, with
Start again among the labels he picked; his own words beside the options pick nothing, as the
proof reads them (`again_word.py`). His other replies there (his own words, a skip, a message in
answer to the question) are carried too, with no line to run: the session reads his words. Each
ask's question counts while `again.json` holds no intent, and an older ask's too: its run says
that a newer question replaced it (`again_order.py`). Once the intent is written, no reply is
read again. `lem ask show` lists each, a pick with the command that runs it, and Lem's board
server wakes the task's live session for one that went to no session or to another. A pick is
heard once by each session, his other words once for the task, as the task's record notes it.
"""

from typing import TYPE_CHECKING

from lem.app.asks import replies
from lem.app.asks.inbox_heard import PERSON
from lem.app.tasks import again_file
from lem.app.tasks.again_order import put_of
from lem.app.tasks.again_word import PICK
from lem.model.owner.sentences import folded
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.ports.plannotator_messages import Put, Replies
    from lem.ports.plannotator_threads import Thread, ThreadMessage, ThreadQuestion
    from lem.records.again import Again, Asked, HeardPick


class Pick(Frozen, frozen=True, kw_only=True):
    """One reply of his to a question of the start again: its id, the session the question went
    to (`to`; None for nobody), his words, and the line that runs a pick of Start again (None
    for his other replies, which the session reads and answers in the thread)."""

    reply: str
    to: str | None = None
    body: str = ""
    run: str | None = None


def asking(found: Again) -> tuple[Asked, ...]:
    """The asks of `found` whose question his pick may answer: each with a question, while the
    file holds no intent."""
    if found.intent is not None:
        return ()
    return tuple(ask for ask in found.asks if put_of(ask) is not None)


def threads_of(port: Replies, found: Again) -> dict[str, Thread]:
    """The thread of each ask of `asking`, read once, by its id."""
    names = dict.fromkeys(ask.thread_id for ask in asking(found) if ask.thread_id)
    return {name: port.thread(name) for name in names}


def picks(block: ThreadQuestion, put: Put) -> str | None:
    """The reply that sent his pick of Start again on the block `block` of the question
    `put`, or None."""
    answer = block.answer
    if block.state != "sent" or answer is None or answer.skipped:
        return None
    if put.key not in {None, block.key}:
        return None
    labels = {folded(label) for label in answer.selected}
    return block.sent_reply_id if folded(PICK) in labels else None


def replies_to(
    message: ThreadMessage, messages: Mapping[str, ThreadMessage]
) -> tuple[str, ...]:
    """His replies to `message` among `messages`: each that sent an answer on a block of it,
    then each of his whose `reply_to` is it, each once."""
    sent = [block.sent_reply_id for block in message.questions]
    said = [
        one.id
        for one in messages.values()
        if one.author.kind == PERSON and one.reply_to == message.id
    ]
    return tuple(dict.fromkeys(filter(None, (*sent, *said))))


def pick_of(slug: str, ask: Asked, reply: str, said: str, *, picked: bool) -> Pick:
    """His reply `reply` to the question of `ask`, his words `said`, with the line `lem task
    again SLUG --reply ID` when it picks Start again."""
    run = f"lem task again {slug} --reply {reply}" if picked else None
    return Pick(reply=reply, to=ask.to, body=said, run=run)


def on_ask(
    slug: str,
    ask: Asked,
    messages: Mapping[str, ThreadMessage],
    skipped: frozenset[str],
) -> tuple[Pick, ...]:
    """His replies to the question of `ask` by the messages of its thread: each pick of Start
    again, and each other reply that the other readers skip (`skipped`)."""
    put = put_of(ask)
    message = messages.get(ask.message_id or "")
    if put is None or message is None:
        return ()
    found = (picks(block, put) for block in message.questions)
    picked = frozenset(filter(None, found))
    return tuple(
        pick_of(slug, ask, reply, body_of(messages, reply), picked=reply in picked)
        for reply in replies_to(message, messages)
        if reply in picked or reply in skipped
    )


def body_of(messages: Mapping[str, ThreadMessage], reply: str) -> str:
    """The words of the reply `reply` among `messages`; none when the thread does not hold it."""
    said = messages.get(reply)
    return said.body if said else ""


def skipped_in(
    asks: tuple[Asked, ...], threads: Mapping[str, Thread]
) -> frozenset[str]:
    """The replies in `threads` that the other readers of a thread skip as replies to the
    questions of `asks` alone (`replies.picks_on`)."""
    again = frozenset(ask.message_id for ask in asks if ask.message_id)
    found = (replies.picks_on(thread.messages, again) for thread in threads.values())
    return frozenset().union(*found)


def heard(pick: Pick, notes: tuple[HeardPick, ...], session: str | None) -> bool:
    """Whether the task's notes `notes` say that `session` heard `pick`: a pick of Start again
    once for each session, until its run writes the intent; his other words once for the task,
    by any session, since no run ends them."""
    readers = {note.session for note in notes if note.reply == pick.reply}
    if pick.run is None:
        return bool(readers)
    return session in readers


def kept(known: Pick | None, pick: Pick) -> Pick:
    """The entry of a reply that two asks carry: the first, but a pick of Start again over his
    other words."""
    if known is None or (known.run is None and pick.run is not None):
        return pick
    return known


def picks_in(
    slug: str, found: Again, threads: Mapping[str, Thread]
) -> tuple[Pick, ...]:
    """Each reply of his to a question of `found` in `threads` that this path carries, once, in
    the order of the asks: a pick with the line `lem task again SLUG --reply ID`, and his other
    replies with none."""
    messages = {one.id: one for thread in threads.values() for one in thread.messages}
    skipped = skipped_in(asking(found), threads)
    carried: dict[str, Pick] = {}
    for ask in asking(found):
        for pick in on_ask(slug, ask, messages, skipped):
            carried[pick.reply] = kept(carried.get(pick.reply), pick)
    return tuple(carried.values())


def read(state: Path, slug: str, port: Replies) -> tuple[Pick, ...]:
    """Each reply of his to a question of the start again of the task `slug` in the state
    folder `state` that this path carries, its threads read through `port`."""
    found = again_file.read_in(state, slug)
    return picks_in(slug, found, threads_of(port, found))
