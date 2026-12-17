"""The owner's No and the sources of his corrections, as the task's session sees them
when it records his No and after a restart (`prompts/session.md`, "His No on record"); and the
question of the wait, by the name of the folder of its copy of `criteria.md` in the Inbox, which
a note of his on that copy names (`hold_question.asked_id`)."""

from typing import TYPE_CHECKING

from msgspec.structs import asdict

from lem.model.asks import place
from lem.model.owner import hold_question
from lem.records.base import Frozen, Moment
from lem.records.questions import Answer

if TYPE_CHECKING:
    from lem.records.questions import Question
    from lem.records.record import Record
    from lem.records.task import Task


class Recovery(Frozen, frozen=True, kw_only=True):
    """Where to check for corrections through the time of the No. Keep the
    session's start point across a move, and name asks, not whole threads."""

    typed_since: Moment
    inbox: tuple[str, ...] = ()
    pages: tuple[str, ...] = ()


class BoardAnswer(Answer, frozen=True, kw_only=True):
    """The answer and the exact question the owner saw."""

    key: str
    question: str
    recover: Recovery


def for_question(task: Task, question: Question) -> BoardAnswer | None:
    """The same sources on the first write, a retry and a restart, even for
    an old answer. The proof identifies one message, never all his notes."""
    if question.answer is None:
        return None
    asks = [
        ask
        for ask in task.asks
        if ask.criteria and ask.criteria.question == question.id
    ]
    recover = Recovery(
        typed_since=min((ask.asked for ask in asks), default=question.asked),
        inbox=tuple(ask.id for ask in asks if ask.place == place.IN_INBOX),
        pages=tuple(ask.id for ask in asks if ask.pages),
    )
    return BoardAnswer(
        key=question.id,
        question=question.question,
        recover=recover,
        **asdict(question.answer),
    )


def pending(record: Record) -> BoardAnswer | None:
    """The answer to the criteria's wait that its session has yet to take."""
    question = hold_question.pending_answer(record.task)
    return for_question(record.task, question) if question else None


def asked(record: Record) -> str | None:
    """The criteria's question that waits, as the folder of its Inbox copy names it; None when
    none waits."""
    return hold_question.asked_id(record.task)
