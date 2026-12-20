"""The owner's picks of Start again on the questions of a task's start again, read in the task's
thread of his Inbox: the one path that carries such a pick to the task's own session.

A pick is the reply that sent his answer on the question block of an ask of `again.json`, with
Start again among the labels he picked; his own words beside the options pick nothing, as the
proof reads them (`again_word.py`). Each ask's question counts while `again.json` holds no
intent, and an older ask's too: its run says that a newer question replaced it
(`again_order.py`). Once the intent is written, no pick is read again. `lem ask show` lists each
pick with the command that runs it, and Lem's board server wakes the task's live session for one
that went to no session or to another.
"""

from typing import TYPE_CHECKING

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
    from lem.records.again import Again, Asked


class Pick(Frozen, frozen=True, kw_only=True):
    """One pick of Start again: his reply's id, the session the ask's question went to (`to`;
    None for nobody), and the line that runs it."""

    reply: str
    to: str | None = None
    run: str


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


def on_ask(ask: Asked, messages: Mapping[str, ThreadMessage]) -> tuple[str, ...]:
    """The replies that sent his pick of Start again on the question of `ask`, by the
    messages of its thread."""
    put = put_of(ask)
    message = messages.get(ask.message_id or "")
    if put is None or message is None:
        return ()
    found = (picks(block, put) for block in message.questions)
    return tuple(reply for reply in found if reply is not None)


def picks_in(
    slug: str, found: Again, threads: Mapping[str, Thread]
) -> tuple[Pick, ...]:
    """Each pick of Start again on a question of `found` in `threads`, once, in the order of
    the asks, with the line `lem task again SLUG --reply ID`."""
    messages = {one.id: one for thread in threads.values() for one in thread.messages}
    found_picks: dict[str, Pick] = {}
    for ask in asking(found):
        for reply in on_ask(ask, messages):
            run = f"lem task again {slug} --reply {reply}"
            found_picks.setdefault(reply, Pick(reply=reply, to=ask.to, run=run))
    return tuple(found_picks.values())


def read(state: Path, slug: str, port: Replies) -> tuple[Pick, ...]:
    """Each pick of Start again on a question of the start again of the task `slug` in the
    state folder `state`, its threads read through `port`."""
    found = again_file.read_in(state, slug)
    return picks_in(slug, found, threads_of(port, found))
