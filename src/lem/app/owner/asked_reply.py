"""The ask of Lem's that the owner's Inbox reply answers, for his decision on no breaker
(`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, task 1: "for the criteria
and a talk's question, the receipt of an ask of `Task.asks` bound to that question"; criterion 9,
decision 42).

`lem decisions log --by owner --reply ID` with no `--breaker` names no question, so the reply
names it: the ask of the task whose message in his Inbox holds a question block that the reply
sent his answer on (state `sent`, `sent_reply_id` equal to it), as `word_reply.py` reads a block.
The act's moment is that ask's receipt, the moment his Inbox took it, as the Inbox's own record
of the ask's message gives it (`created_at`), the clock his reply's moment is read by too. The
question Lem sent is its message, with no key, so that his pick on any block of it that the
reply sent can be the decision's `--chose`. A whole sentence of the note on his answer counts as
a pick here, as it proves the decision (`word_reply.note_of`, `Act.note_proves`). When the reply
sent answers on the messages of two asks, the ask is the one whose answers pick `--chose`. The
reply proves nothing when no ask of the task reached his Inbox, when it answers no ask's message
(a reply to Lem's merge question, or one in another task's thread), or when two asks it answers
both pick `--chose`.
"""

from typing import TYPE_CHECKING

from lem.app.criteria import where
from lem.app.owner import word_reply
from lem.app.owner.asked import Asked
from lem.app.owner.word import Act
from lem.kernel.errors import Refusal
from lem.model.owner.sentences import folded
from lem.ports.plannotator_messages import Put

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_messages import Replies
    from lem.ports.plannotator_threads import ThreadMessage
    from lem.records.asks import Ask, Receipt
    from lem.records.task import Task

# An ask that reached the owner's Inbox, with its receipt.
type Sent = tuple[Ask, Receipt]


def sent_of(task: Task) -> tuple[Sent, ...]:
    """Each ask of `task` that the owner's Inbox took, with its receipt."""
    receipts = ((ask, ask.receipt) for ask in task.asks)
    return tuple((ask, receipt) for ask, receipt in receipts if receipt is not None)


def put_of(receipt: Receipt) -> Put:
    """The ask's message in the owner's Inbox, with no key: every block of it."""
    return Put(thread_id=receipt.thread_id, message_id=receipt.message_id)


def picks(
    receipt: Receipt, message: ThreadMessage | None, reply: str
) -> tuple[str, ...]:
    """What the reply `reply` picks or says on the blocks of the ask's message `message`, with
    the whole sentences of the note on each answer, which prove a decision on no breaker as a
    pick does (`Act.note_proves`); none when it sent no answer there."""
    answers = word_reply.answers(put_of(receipt), message, reply)
    picked = tuple(pick for answer in answers for pick in word_reply.picks_of(answer))
    return (*picked, *word_reply.note_of(answers, proves=True))


def refused(task: Task, reply: str, why: str) -> Refusal:
    """The refusal of a reply that answers no ask of `task` Lem can bind it to."""
    return Refusal(
        "owner-word-reply",
        f"{why}, so the owner's reply {reply} proves no decision of his on {task.slug}",
        f"give the id of the owner's reply to an ask of {task.slug} in its Inbox thread with "
        "--reply, or one whole sentence of a message he typed in this session with --typed; "
        "with neither, ask the owner and wait for his answer",
    )


def bound(
    task: Task, reply: str, chose: str, messages: dict[str, ThreadMessage]
) -> Sent:
    """The ask of `task` whose message in `messages` the reply `reply` answers; of two, the one
    whose answers pick `chose`."""
    answered = [
        (ask, receipt)
        for ask, receipt in sent_of(task)
        if picks(receipt, messages.get(receipt.message_id), reply)
    ]
    if len(answered) > 1:
        wanted = folded(chose)
        answered = [
            (ask, receipt)
            for ask, receipt in answered
            if wanted
            in {
                folded(one)
                for one in picks(receipt, messages.get(receipt.message_id), reply)
            }
        ]
    if not answered:
        raise refused(
            task,
            reply,
            f"{reply} sends no answer on the message of an ask of {task.slug} in the owner's "
            "Inbox: it answers another message, or one in another task's thread",
        )
    if len(answered) > 1:
        listed = ", ".join(ask.id for ask, _ in answered)
        raise refused(task, reply, f"{reply} picks {chose!r} on two asks, {listed}")
    return answered[0]


def messages_of(sent: tuple[Sent, ...], replies: Replies) -> dict[str, ThreadMessage]:
    """Each message of the threads of the asks `sent`, by its id, read from `replies`."""
    threads = sorted({receipt.thread_id for _, receipt in sent})
    return {
        message.id: message
        for thread in threads
        for message in replies.thread(thread).messages
    }


def replied(task: Task, reply: str, chose: str, replies: Replies) -> Asked:
    """His decision `chose` on no breaker of `task` that his Inbox reply `reply` answers: the act
    with the receipt of the ask it answers as its moment, and that ask's message as the
    question Lem sent, read from the threads of the task's asks in `replies`."""
    sent = sent_of(task)
    if not sent:
        raise refused(task, reply, f"no ask of {task.slug} reached the owner's Inbox")
    messages = messages_of(sent, replies)
    ask, receipt = bound(task, reply, chose, messages)
    act = Act(
        task=task.slug,
        kind="question",
        since=messages[receipt.message_id].created_at,
        what=f"the owner's answer to the ask {ask.id} of {task.slug}",
        pick=chose,
        note_proves=True,
    )
    return Asked(act=act, put=put_of(receipt))


def replied_of(
    folder: Path, slug: str, reply: str, chose: str, replies: Replies
) -> Asked:
    """`replied` for the task `slug` of the workspace `folder` is in, as its record is now."""
    task = where.acting_of(folder, slug).read().task
    return replied(task, reply, chose, replies)
