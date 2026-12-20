"""The order in which the asks of a start again went out, and the refusal of the owner's answer to
one that a newer ask replaced.

Lem writes an ask into `again.json` after its send, so a slow send can put two asks there in
another order than their questions in the task's thread; the thread's order is the order the
owner saw them in. An ask with a question takes its place by its message in the thread, and an
ask with none (a talk's line, a word a refusal spent) keeps its place by its moment among them.
With fewer than two asks with a question, the order needs no read of the Inbox. His reply that
answers the question of an ask a newer one replaced is refused with its own line, before the
intent is read, so that a stale pick starts nothing. An ask that holds the newest ask's own
message is that question again, never an older one.
"""

import os
from functools import partial
from typing import TYPE_CHECKING

from lem.app.asks import inbox
from lem.app.tasks import again_file
from lem.kernel.errors import Refusal
from lem.ports.plannotator_messages import Put
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_threads import Thread
    from lem.records.again import Again, Asked
    from lem.records.base import Moment

# The place of each message of a thread, in the order the Inbox took them, by the message's id.
type Places = dict[str, int]
# The fewest asks with a question whose order the thread has to give.
ORDERED = 2
# The refusal of his answer to a question of the start again that a newer one replaced.
OLDER = "again-older-ask"


def put_of(ask: Asked) -> Put | None:
    """The question of an ask of the start again in the owner's Inbox; None for one with no
    question."""
    if ask.thread_id is None or ask.message_id is None:
        return None
    return Put(thread_id=ask.thread_id, message_id=ask.message_id, key=ask.key)


def threads_of(folder: Path, found: Again) -> tuple[Thread, ...]:
    """The threads of the asks of `found` that have a question, each read once from the
    owner's Inbox; none with fewer than two such asks, whose order needs no read."""
    puts = [put for put in map(put_of, found.asks) if put is not None]
    if len(puts) < ORDERED:
        return ()
    port = inbox.bound(folder, os.environ)
    names = dict.fromkeys(put.thread_id for put in puts)
    return tuple(port.thread(name) for name in names)


def places_in(threads: tuple[Thread, ...]) -> Places:
    """The place of each message of `threads`, in the order the Inbox took them."""
    return {
        message.id: index
        for thread in threads
        for index, message in enumerate(thread.messages)
    }


def ordered(found: Again, places: Places) -> tuple[Asked, ...]:
    """The asks of `found` in the order they went out: each ask with no question in its place
    by its `at`, and the asks with a question in the places theirs take, by the order of their
    messages in the thread (`places`), one the thread does not hold first, by its `at`."""
    by_at = sorted(found.asks, key=lambda ask: ask.at)
    asked = [ask for ask in by_at if put_of(ask) is not None]
    by_thread = iter(sorted(asked, key=partial(place_of, places=places)))
    return tuple(next(by_thread) if put_of(ask) else ask for ask in by_at)


def place_of(ask: Asked, places: Places) -> tuple[int, Moment]:
    """Where the question of `ask` is in the thread (`places`; first when it is not there),
    then its moment."""
    return places.get(ask.message_id or "", -1), ask.at


def earlier(found: Again, places: Places) -> tuple[Put, ...]:
    """The question of each ask of the start again that a newer ask replaced: every ask with a
    question but the newest, by the order they went out, and none whose message is the newest
    ask's own, as when one send's receipt was written twice."""
    asks = ordered(found, places)
    newest = asks[-1].message_id if asks else None
    olds = [ask for ask in asks[:-1] if ask.message_id != newest]
    return tuple(put for put in map(put_of, olds) if put is not None)


def older(slug: str, reply: str, newest: Put | None) -> Refusal:
    """The refusal of his reply `reply` on a question of the start again of `slug` that a newer
    question replaced, which names the newest by its message when it has one."""
    where = (
        "" if newest is None else f": the question is now message {newest.message_id}"
    )
    return Refusal(
        OLDER,
        f"the owner's reply {reply} answers an older question of Lem's on the start again of "
        f"{slug}, and a newer question replaced it{where}. Nothing was started: the task, its "
        "branch and its worktree stay as they were",
        f"tell the owner in the Inbox thread of {slug} that a newer question replaced the one "
        "he answered, and wait for his answer to the newest one",
    )


def replaced(folder: Path, slug: str, reply: str | None) -> None:
    """Refuse the owner's reply `reply` when it answers the question of an ask of the start
    again that a newer ask replaced; any other proof, and any proof once the start again ran
    to its end, passes to the checks of his word and of an ended task."""
    found = again_file.read(places.workspace(folder), slug)
    if reply is None or found.done:
        return
    threads = threads_of(folder, found)
    order = places_in(threads)
    olds = {put.message_id for put in earlier(found, order)}
    asked = [one for thread in threads for one in thread.messages if one.id in olds]
    if not any(
        block.state == "sent" and block.sent_reply_id == reply
        for message in asked
        for block in message.questions
    ):
        return
    raise older(slug, reply, put_of(ordered(found, order)[-1]))
