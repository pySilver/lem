"""The answer a task's session can take from the criteria's wait: his No typed in a session
before, which the session after it takes (`prompts/session.md`, "His No on record"); and the
question of the wait, by the name of the folder of its copy of `criteria.md` in the Inbox, which
a note of his on that copy names (`hold_question.asked_id`)."""

from typing import TYPE_CHECKING

from msgspec.structs import asdict

from lem.model.owner import hold_question
from lem.records.questions import Answer

if TYPE_CHECKING:
    from lem.records.record import Record


class BoardAnswer(Answer, frozen=True, kw_only=True):
    """The answer and the exact question the owner saw."""

    key: str
    question: str


def pending(record: Record) -> BoardAnswer | None:
    """The answer to the criteria's wait that its session has yet to take."""
    question = hold_question.pending_answer(record.task)
    if question is None or question.answer is None:
        return None
    return BoardAnswer(
        key=question.id, question=question.question, **asdict(question.answer)
    )


def asked(record: Record) -> str | None:
    """The criteria's question that waits, as the folder of its Inbox copy names it; None when
    none waits."""
    return hold_question.asked_id(record.task)
