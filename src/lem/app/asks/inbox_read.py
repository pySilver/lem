"""The owner's answers to an ask in the Inbox, read from the Inbox's own record of each question by
`MESSAGE/KEY` (`read_thread` with `format: "full"`), never from the words of a reply: so a reply
that answers two messages, each with a Q1, binds each answer to its own message's key
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "One answer, wherever it comes from").

Only a `sent` answer is his: a pick he has not sent yet (`picked`) answers nothing. A question
the Inbox holds with no pick still waits. A pick that names no option of the question, or his
own words for a choice (`Other`), is a fault for that question alone, which the session reads.
"""

from functools import reduce
from typing import TYPE_CHECKING

from lem.model.asks import answer_lines, feedback, picked
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.ports.plannotator_threads import (
        ThreadAnswer,
        ThreadMessage,
        ThreadQuestion,
    )
    from lem.records.asks import Ask, Question

SENT = "sent"


class InboxRead(Frozen, frozen=True, kw_only=True):
    """What the Inbox holds of an ask's answers: each answer Lem read, and each it could not."""

    picks: tuple[picked.Pick, ...] = ()
    faults: tuple[str, ...] = ()

    def plus(self, other: InboxRead) -> InboxRead:
        """This read, then `other`."""
        picks = (*self.picks, *other.picks)
        return InboxRead(picks=picks, faults=(*self.faults, *other.faults))


def said_of(answer: ThreadAnswer) -> answer_lines.Said:
    """The Inbox's answer in the form a page's lines are read into."""
    return answer_lines.Said(
        picks=answer.selected,
        other=answer.other or None,
        text=answer.text or None,
        note=answer.note or None,
        skipped=answer.skipped,
    )


def sent(message: ThreadMessage, question: Question) -> ThreadQuestion | None:
    """The Inbox's record of `question` in its message, when he sent an answer to it."""
    keyed = {one.key: one for one in message.questions}
    found = keyed.get(question.key or "")
    if found is None or found.state != SENT or found.answer is None:
        return None
    return found


def read_one(question: Question, message: ThreadMessage) -> InboxRead:
    """The answer the Inbox holds for `question` of the ask whose message is `message`."""
    found = sent(message, question)
    if found is None or found.answer is None:
        return InboxRead()
    said = said_of(found.answer)
    fault = picked.fault_of(question, said)
    if fault is not None:
        return InboxRead(faults=(fault,))
    pick = picked.pick_of(question, said, found.sent_reply_id)
    return InboxRead(picks=(pick,) if pick else ())


def read_ask(ask: Ask, message: ThreadMessage) -> InboxRead:
    """The answers the Inbox holds for the questions of `ask`, whose message is `message`."""
    read = (read_one(question, message) for question in ask.questions)
    return reduce(InboxRead.plus, read, InboxRead())


def own_words(body: str) -> str:
    """His own words in a reply: all but the answers' part and Plannotator's own lines; empty
    when the reply holds only his picks."""
    return feedback.parts_of(body).rest
