"""The owner's replies to the questions of a task's start again, read in the task's thread of
his Inbox: the one path that carries them to the task's own session, since the other readers of
the thread skip each that answers them alone (`app/asks/replies.py:picks_on`).

A pick is the reply that sent his answer on the question block of an ask of `again.json`, with
Start again among the labels he picked; his own words beside the options pick nothing, as the
proof reads them (`again_word.py`). His other replies there (his own words, a skip, a message in
answer to the question) are carried too, with no line to run: the session reads his words.
Nothing waits once `again.json` holds the intent or the task ended (`waits`). A pick on the newest
question is carried until then; one he sent before a newer ask replaced its question (a new
question, or the word a refusal spent) is carried no more; one he sent on an older question
after that is carried for its run to say that a newer question replaced it (`again_newer.py`).
`lem ask show` lists each, a pick with the command that runs it, and Lem's board server wakes
the task's live session for one that went to no session or to another. Each session hears a
replaced pick once, and the task hears his other words once, as the task's record notes it.
"""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.asks import replies
from lem.app.asks.inbox_heard import PERSON
from lem.app.tasks import again_file, again_newer
from lem.app.tasks.again_order import put_of
from lem.app.tasks.again_word import PICK
from lem.model.owner.need import ENDED
from lem.model.owner.sentences import folded
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.ports.plannotator_messages import Put, Replies
    from lem.ports.plannotator_threads import Thread, ThreadMessage, ThreadQuestion
    from lem.records.again import Again, Asked, HeardPick
    from lem.records.task import Task


class Pick(Frozen, frozen=True, kw_only=True):
    """One reply of his to a question of the start again: its id, the session the question went
    to (`to`; None for nobody), his words, the line that runs a pick of Start again (None for
    his other replies, which the session reads and answers in the thread), and whether he sent
    it on a question that a newer ask had replaced (`replaced`), which its run refuses."""

    reply: str
    to: str | None = None
    body: str = ""
    run: str | None = None
    replaced: bool = False


def asking(found: Again) -> tuple[Asked, ...]:
    """The asks of `found` whose question his pick may answer: each with a question, while the
    file holds no intent."""
    if found.intent is not None:
        return ()
    return tuple(ask for ask in found.asks if put_of(ask) is not None)


def waits(task: Task, found: Again) -> bool:
    """Whether the start again `found` of `task` waits for his answer: the task did not end,
    and the file holds a question and no intent."""
    return task.status not in ENDED and bool(asking(found))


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


def pick_of(
    slug: str,
    ask: Asked,
    reply: str,
    messages: Mapping[str, ThreadMessage],
    *,
    picked: bool,
) -> Pick:
    """His reply `reply` to the question of `ask`, his words as `messages` hold them (none when
    they do not), with the line `lem task again SLUG --reply ID` when it picks Start again."""
    said = messages.get(reply)
    body = said.body if said else ""
    run = f"lem task again {slug} --reply {reply}" if picked else None
    return Pick(reply=reply, to=ask.to, body=body, run=run)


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
        pick_of(slug, ask, reply, messages, picked=reply in picked)
        for reply in replies_to(message, messages)
        if reply in picked or reply in skipped
    )


def carried_on(
    slug: str,
    pair: tuple[Asked, Asked | None],
    messages: Mapping[str, ThreadMessage],
    skipped: frozenset[str],
) -> tuple[Pick, ...]:
    """His replies to the question of the first ask of `pair` (`on_ask`), each as `current`
    carries it by the second, the ask that replaced that question."""
    now = partial(current, newer=pair[1], messages=messages)
    found = on_ask(slug, pair[0], messages, skipped)
    return tuple(filter(None, map(now, found)))


def current(
    pick: Pick, newer: Asked | None, messages: Mapping[str, ThreadMessage]
) -> Pick | None:
    """`pick` as this path carries it, given the ask `newer` that replaced its question: as it
    is while none did; marked `replaced` when he sent it after `newer`; None for a pick of
    Start again he sent before, which a refusal ended or a newer question replaced."""
    if newer is None:
        return pick
    if again_newer.sent_after(pick.reply, newer, messages):
        return replace(pick, replaced=True)
    return None if pick.run else pick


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
    once for each session; his other words once for the task, by any session, since no run
    ends them. `lem ask show` lists a pick on the newest question until its end all the same."""
    readers = {note.session for note in notes if note.reply == pick.reply}
    if pick.run is None:
        return bool(readers)
    return session in readers


def kept(known: Pick | None, pick: Pick) -> Pick:
    """The entry of a reply that two asks carry: the first, but a pick of Start again over his
    other words, and `replaced` when either is, since the run refuses it then."""
    if known is None:
        return pick
    chosen = pick if known.run is None and pick.run is not None else known
    return replace(chosen, replaced=known.replaced or pick.replaced)


def picks_in(
    slug: str, found: Again, threads: Mapping[str, Thread]
) -> tuple[Pick, ...]:
    """Each reply of his to a question of `found` in `threads` that this path carries, once, in
    the order the asks went out (`again_order.ordered`): a pick with the line `lem task again
    SLUG --reply ID`, and his other replies with none."""
    if not asking(found):
        return ()
    messages = {one.id: one for thread in threads.values() for one in thread.messages}
    skipped = skipped_in(asking(found), threads)
    carried: dict[str, Pick] = {}
    for pair in again_newer.paired(found, threads):
        for pick in carried_on(slug, pair, messages, skipped):
            carried[pick.reply] = kept(carried.get(pick.reply), pick)
    return tuple(carried.values())


def read(state: Path, slug: str, port: Replies) -> tuple[Pick, ...]:
    """Each reply of his to a question of the start again of the task `slug` in the state
    folder `state` that this path carries, its threads read through `port`."""
    found = again_file.read_in(state, slug)
    return picks_in(slug, found, threads_of(port, found))
