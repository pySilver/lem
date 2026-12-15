"""The owner's late answer to an ask none of whose questions waits, as the list of his replies and
the server's wake read it (`docs/plans/2026-12-04-answered-reply-clears.md`, question 5 of the
plan talk).

When the page answered the last question of an ask and its withdrawal in the Inbox is still due,
he can still answer that question in his Inbox. Such a reply is listed for the ask, and wakes a
session for it, only when the Inbox's record of the ask's message holds an answer that reply
sent to one of its questions that a take would say and that no take read: his pick, or words Lem
cannot read. A plain note, a skip, or a note with no pick after such an ask is never listed and
wakes nobody, since no take could read it as an answer. Neither is any reply after the criteria's
ask that no longer waits: its answer is on the criteria's wait, so a take of the reply marks
nothing and could never clear it. An ask whose question waits counts every reply after its
message, as before.

The ask of a version of the mockup that no longer waits is owed one more reply: his own words
after its message and before the next version's (`version_words`), which are his notes on the
next version (`docs/plans/2026-12-14-clickable-mockup-before-the-yes.md`, "His answer on a
version, way by way", row E). So such a reply is listed, wakes the session, and the put of the
next version waits for its take (`mockup_checks.read_first`). A reply after the next version's
message counts for that version alone.
"""

from typing import TYPE_CHECKING

from lem.app.asks import inbox_read
from lem.model.asks import made, mockup_end

if TYPE_CHECKING:
    from lem.ports.plannotator import Inbox
    from lem.ports.plannotator_threads import Thread, ThreadMessage
    from lem.records.asks import Ask, Question
    from lem.records.record import Record

OPEN = "open"


def late_in(message: ThreadMessage, question: Question, reply: str) -> bool:
    """Whether the Inbox's record of `question` in its message `message` holds an answer the
    reply `reply` sent that a take would say and that no take read: his pick, or words Lem
    cannot read; never a skip or a note alone, which answer nothing."""
    read = inbox_read.read_one(question, message)
    faults = any(one.reply == reply for one in read.faults)
    picks = (one for one in read.picks if one.reply == reply)
    return faults or any(not one.repeats(question) for one in picks)


def late_answer(thread: Thread, ask: Ask, reply: str) -> bool:
    """Whether the reply `reply` in `thread` is a late answer of his to `ask`: an answer to one
    of its questions, answered or withdrawn before, that no take read."""
    message_id = ask.receipt.message_id if ask.receipt else ""
    message = next((one for one in thread.messages if one.id == message_id), None)
    if message is None:
        return False
    return any(
        late_in(message, question, reply)
        for question in ask.questions
        if question.state != OPEN
    )


def versions_of(asks: tuple[Ask, ...]) -> frozenset[str]:
    """The message of each ask of a version of the mockup among `asks` that the Inbox took, by
    its id."""
    return frozenset(
        ask.receipt.message_id
        for ask in asks
        if mockup_end.is_version(ask) and ask.receipt is not None
    )


def version_words(
    thread: Thread, ask: Ask, reply: str, versions: frozenset[str]
) -> bool:
    """Whether the reply `reply` in `thread` holds the owner's own words on the version `ask`
    shows: it comes after the ask's message, no message of a later version (`versions`, the
    messages of the task's versions) comes between them, and it holds his own words."""
    if not mockup_end.is_version(ask) or ask.receipt is None:
        return False
    ids = [one.id for one in thread.messages]
    message = ask.receipt.message_id
    if message not in ids or reply not in ids:
        return False
    start = ids.index(message)
    end = ids.index(reply)
    if end <= start:
        return False
    if versions.intersection(ids[start + 1 : end]):
        return False
    return bool(inbox_read.own_words(thread.messages[end].body).strip())


def owed(thread: Thread, ask: Ask, reply: str, versions: frozenset[str]) -> bool:
    """Whether a take owes `ask` a read of the reply `reply` in `thread`: a question of it
    waits, the reply is a late answer of his to it, or, for a version of the mockup, it holds
    his words on it after its answer (`version_words`; `versions`, the messages of the task's
    versions). The criteria's ask is never owed a late answer: its answer lives on the
    criteria's wait, and no take of it marks a late reply."""
    if made.waiting(ask):
        return True
    if ask.criteria is not None:
        return False
    return late_answer(thread, ask, reply) or version_words(
        thread, ask, reply, versions
    )


def sent(record: Record) -> tuple[Ask, ...]:
    """The asks of `record` the Inbox took, in their order."""
    return tuple(ask for ask in record.task.asks if ask.receipt is not None)


def scanned(record: Record, inbox: Inbox) -> tuple[Ask, ...]:
    """The asks whose threads `lem ask show` reads for his replies: every sent ask, so that a
    late answer to one that no longer waits is listed too; none while no ask waits and the Inbox
    does not run, since such an answer stays in the Inbox until the next read. A caller with an
    ask that waits has refused an Inbox that does not run already."""
    asks = sent(record)
    waits = any(map(made.waiting, asks))
    if not asks or waits or inbox.status().running:
        return asks
    return ()
