"""The order in which the asks of a start again went out, and the refusal of the owner's answer to
one that a newer ask replaced.

Lem writes an ask into `again.json` after its send, so a slow send can put two asks there in
another order than their questions in his Inbox; the Inbox's order is the order the owner saw
them in. An ask with a question takes its place by the moment the Inbox took its message, which
compares across threads, as when he archived the task's thread and the next question opened a
new one; the place in a thread only breaks a tie. An ask with none (a talk's line, a word a
refusal spent) keeps its place by its moment among them.
With fewer than two asks with a question, the order needs no read of the Inbox. The ask that
replaced a question is the next that holds another message (`newer_of`), as `again_newer.py`
reads it too: two asks of one message are one question, as when a send's receipt was written
twice. His reply that answers the question of an ask a newer one replaced is refused with its
own line, before the intent is read, so that a stale pick starts nothing.
"""

import os
from functools import partial
from itertools import compress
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

# The moment the Inbox took each message of the threads, and its place in its thread for a tie,
# by the message's id.
type Places = dict[str, tuple[Moment, int]]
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


def questions(found: Again) -> tuple[Put, ...]:
    """The question of each ask of `found` that has one, in the file's order."""
    return tuple(put for put in map(put_of, found.asks) if put is not None)


def read_threads(folder: Path, puts: tuple[Put, ...]) -> tuple[Thread, ...]:
    """The thread of each of the questions `puts`, each read once from the owner's Inbox."""
    port = inbox.bound(folder, os.environ)
    names = dict.fromkeys(put.thread_id for put in puts)
    return tuple(port.thread(name) for name in names)


def threads_of(folder: Path, found: Again) -> tuple[Thread, ...]:
    """The threads of the asks of `found` that have a question, for their order; none with
    fewer than two such asks, whose order needs no read."""
    puts = questions(found)
    return read_threads(folder, puts) if len(puts) >= ORDERED else ()


def places_in(threads: tuple[Thread, ...]) -> Places:
    """The moment the Inbox took each message of `threads`, with its place in its thread."""
    return {
        message.id: (message.created_at, index)
        for thread in threads
        for index, message in enumerate(thread.messages)
    }


def ordered(found: Again, places: Places) -> tuple[Asked, ...]:
    """The asks of `found` in the order they went out: each ask with no question in its place
    by its `at`, and the asks with a question in the places theirs take, by when the Inbox took
    their messages (`places`), one no thread holds first, by its `at`."""
    by_at = sorted(found.asks, key=lambda ask: ask.at)
    asked = [ask for ask in by_at if put_of(ask) is not None]
    by_inbox = iter(sorted(asked, key=partial(place_of, places=places)))
    return tuple(next(by_inbox) if put_of(ask) else ask for ask in by_at)


def place_of(ask: Asked, places: Places) -> tuple[bool, tuple[Moment, int], Moment]:
    """When the Inbox took the question of `ask`, with its place in its thread (`places`;
    first, by its `at`, when no thread holds it), then its moment."""
    held = places.get(ask.message_id or "")
    return held is not None, held or (ask.at, -1), ask.at


def newer_of(asks: tuple[Asked, ...], index: int) -> Asked | None:
    """The ask that replaced the question of the ask at `index` of `asks`, in the order they
    went out: the first after it that holds another message; None while it is the newest."""
    message = asks[index].message_id
    later = asks[index + 1 :]
    return next((one for one in later if one.message_id != message), None)


def earlier(found: Again, places: Places) -> tuple[Put, ...]:
    """The question of each ask of the start again that a newer ask replaced (`newer_of`), by
    the order they went out: a newer question, a talk's line or a word a refusal spent."""
    asks = ordered(found, places)
    newer = map(partial(newer_of, asks), range(len(asks)))
    olds = compress(asks, [one is not None for one in newer])
    return tuple(filter(None, map(put_of, olds)))


def older(slug: str, reply: str, newest: Put | None) -> Refusal:
    """The refusal of his reply `reply` on a question of the start again of `slug` that a newer
    ask replaced: a newer question in his Inbox, `newest`, named by its message; with None, an
    ask in the session (a talk's line, or a word a refusal spent), which he answers there."""
    asked = f"the owner's reply {reply} answers an older question of Lem's on the start again"
    kept = (
        "Nothing was started: the task, its branch and its worktree stay as they were"
    )
    if newest is None:
        return Refusal(
            OLDER,
            f"{asked} of {slug}, and a later ask in the session replaced it, a question there "
            f"or a refusal that spent his word. {kept}",
            f"tell the owner in the Inbox thread of {slug} that his pick no longer counts, and "
            "that he answers the newer question in the task's session or says the start again "
            "there once more",
        )
    return Refusal(
        OLDER,
        f"{asked} of {slug}, and a newer question replaced it: the question is now message "
        f"{newest.message_id}. {kept}",
        f"tell the owner in the Inbox thread of {slug} that a newer question replaced the one "
        "he answered, and wait for his answer to the newest one",
    )


def replaced(folder: Path, slug: str, reply: str | None) -> None:
    """Refuse the owner's reply `reply` when it answers the question of an ask of the start
    again that a newer ask replaced; any other proof, and any proof once the start again ran
    to its end, passes to the checks of his word and of an ended task. Whether a newer ask
    replaced any question does not hang on the order of the questions, so the Inbox is read
    only when one did."""
    found = again_file.read(places.workspace(folder), slug)
    if reply is None or found.done or not earlier(found, {}):
        return
    threads = read_threads(folder, questions(found))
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
