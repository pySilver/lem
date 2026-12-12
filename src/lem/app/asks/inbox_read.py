"""The owner's answers to an ask in the Inbox, read from the Inbox's own record of each question by
`MESSAGE/KEY` (`read_thread` with `format: "full"`), never from the words of a reply: so a reply
that answers two messages, each with a Q1, binds each answer to its own message's key
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "One answer, wherever it comes from").

Only a `sent` answer is his: a pick he has not sent yet (`picked`) answers nothing. A question
the Inbox holds with no pick still waits. A pick that names no option of the question, or his
own words for a choice question, under `Other` or with no pick, is a fault for that question
alone, which the session reads; each fault keeps the reply that carried it. A question whose
answer on record came from the same reply gives no fault, so a later read of the thread does not
report again words the session took (`docs/plans/2026-12-04-ask-answers-never-lost.md`, decision
4); his words in another reply, after an answer from a page, the terminal or an earlier reply,
are a fault until a take read that reply for that question (`Question.late`), so they are never
dropped with no word, and said once (`docs/plans/2026-12-04-answered-reply-clears.md`, criteria
1 and 3). On the ask of a change of his, a pick that carries his words is such a fault too, once
the answer has no fault of form (`model/asks/bare_answer.py`): only a bare Yes or No answers it.
His words that ask for an explainer of the page, under `Other` or in a question's text box, are
read before all of that: no answer and no fault, but a request for an explainer of a question that
waits, given once (`model/asks/explain_asked.py`). On the ask of a change of his they are words
like any other: that ask is never closed and put again, since only `lem decisions criterion`
writes it.
"""

from functools import reduce
from typing import TYPE_CHECKING

from lem.model.asks import (
    answer_lines,
    bare_answer,
    explain_asked,
    feedback,
    picked,
    unread,
)
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.ports.plannotator_threads import (
        Thread,
        ThreadAnswer,
        ThreadMessage,
        ThreadQuestion,
    )
    from lem.records.asks import Ask, Question

SENT = "sent"


class InboxRead(Frozen, frozen=True, kw_only=True):
    """What the Inbox holds of an ask's answers: each answer Lem read, each it could not, and
    each request of his for an explainer, with the reply that carried it."""

    picks: tuple[picked.Pick, ...] = ()
    faults: tuple[unread.Unread, ...] = ()
    explain: tuple[explain_asked.Request, ...] = ()

    def plus(self, other: InboxRead) -> InboxRead:
        """This read, then `other`."""
        return InboxRead(
            picks=(*self.picks, *other.picks),
            faults=(*self.faults, *other.faults),
            explain=(*self.explain, *other.explain),
        )

    def dated(self, taken_at: picked.Dates) -> picked.Picks:
        """Each pick with the moment the Inbox took the reply that sent it, as `taken_at` gives
        each message of the task's threads by its id."""
        return picked.dated(self.picks, taken_at)

    def told(self, slug: str, ask: str) -> tuple[str, ...]:
        """Each fault as the session reads it, the line that takes his words naming the task
        `slug` and the ask `ask`."""
        return tuple(one.told(slug, ask) for one in self.faults)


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


def read_one(
    question: Question, message: ThreadMessage, *, bare: bool = False
) -> InboxRead:
    """The answer the Inbox holds for `question` of the ask whose message is `message`, or his
    request for an explainer; with `bare`, a question of the ask of a change of his, which
    takes a bare Yes or No."""
    found = sent(message, question)
    if found is None or found.answer is None:
        return InboxRead()
    return read_said(question, said_of(found.answer), found.sent_reply_id, bare=bare)


def read_said(
    question: Question, said: answer_lines.Said, reply: str | None, *, bare: bool
) -> InboxRead:
    """What the answer `said` that the reply `reply` sent gives `question`: his request for an
    explainer, read first (`explain_asked.py`), a fault, or a pick; with `bare`, as `read_one`
    says, and no request for an explainer."""
    request = None if bare else explain_asked.requested(question, said, reply)
    if request is not None:
        return InboxRead(explain=explain_asked.given(question, request))
    fault = unread.unread_of(question, said, reply)
    if fault is None and bare:
        fault = bare_answer.worded(question, said, reply)
    if fault is not None:
        return InboxRead(faults=() if fault.taken(question) else (fault,))
    pick = picked.pick_of(question, said, reply)
    return InboxRead(picks=(pick,) if pick else ())


def read_ask(ask: Ask, message: ThreadMessage) -> InboxRead:
    """The answers the Inbox holds for the questions of `ask`, whose message is `message`."""
    bare = ask.change is not None
    read = (read_one(question, message, bare=bare) for question in ask.questions)
    return reduce(InboxRead.plus, read, InboxRead())


def carried(ask: Ask, reply: str, thread: Thread) -> tuple[int, ...]:
    """The number of each question of `ask` whose answer in the reply `reply` Lem could not
    read, his words, which the session takes one by one, but one for which a take read that
    reply (`Unread.taken`): read from the ask's message as its thread `thread` holds it now;
    none when the thread no longer holds it."""
    if ask.receipt is None:
        return ()
    shown = {one.id: one for one in thread.messages}
    message = shown.get(ask.receipt.message_id)
    if message is None:
        return ()
    faults = read_ask(ask, message).faults
    return tuple(one.number for one in faults if one.reply == reply)


def own_words(body: str) -> str:
    """His own words in a reply: all but the answers' part and Plannotator's own lines; empty
    when the reply holds only his picks."""
    return feedback.parts_of(body).rest
