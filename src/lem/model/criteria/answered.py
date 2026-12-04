"""An answer to the criteria named by the question it answers (`--question ID` of `lem criteria
approve` and `change --typed`; `docs/plans/2026-12-04-questions-on-plannotator.md`, "The
criteria answer").

His answer counts only for the question of the wait that stands: the recorded `criterion`
question of the wait, or the one its hold names before any is recorded (`model/asks/waits.py`).
A new wait has a new question id, so an answer to an older one records nothing: a Yes to a
question answered Yes before repeats its receipt, and names the approval that ended its wait only
when the record names it exactly (`Waited.ended_by` of the wait that began when that question was
asked, which the first wait of an interview does not set); any other answer to an older question
is refused with the answer on record and where it came from, and the session says in the thread
that he answered an older text.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.asks import waits as ask_waits
from lem.model.criteria import waits

if TYPE_CHECKING:
    from lem.records.questions import Answer, Question
    from lem.records.task import Task

# Where an answer came from, as the receipt says it.
PLACES = MappingProxyType(
    {
        "page": "on the page at the Mac",
        "inbox": "in the Inbox",
        "typed": "in the terminal",
    }
)


def standing(task: Task, question: str) -> bool:
    """Whether `question` is the question of the criteria's wait that stands."""
    hold = waits.hold_of(task)
    return hold is not None and ask_waits.wait_id(task, hold) == question


def on_record(task: Task, question: str) -> Question | None:
    """The task's question `question`, or None."""
    return next((one for one in task.questions if one.id == question), None)


def ended_by(task: Task, question: Question) -> int | None:
    """The approval that ended the wait `question` was asked for, when the record names it
    exactly; else None."""
    wait = task.criteria.waited
    if wait is None or wait.since != question.asked:
        return None
    return wait.ended_by


def where_from(answer: Answer) -> str:
    """Where an answer came from, in words."""
    return PLACES.get(answer.came or "", f"from the {answer.source}")


def said_of(task: Task, question: str) -> str:
    """What the record holds for `question`: no such question, no answer, or the answer with
    where and when it came."""
    found = on_record(task, question)
    named = f"the question {question} of {task.slug}'s criteria"
    if found is None:
        return f"{task.slug} has no question {question} of its criteria"
    answer = found.answer
    if answer is None:
        return f"{named} was asked of an older text and has no answer"
    at = answer.at.strftime("%Y-%m-%d %H:%M")
    came = where_from(answer)
    return f"{named} was answered {answer.label!r} {came} at {at} UTC, of an older text"


def older(task: Task, question: str) -> Refusal:
    """The refusal of an answer to `question`, which is not the wait that stands."""
    said = said_of(task, question)
    return Refusal(
        "older-text",
        f"{said}: nothing was recorded",
        "say in the thread, in one line, that the owner answered an older text; the criteria "
        f"that wait now are asked by their own ask (lem ask show {task.slug})",
    )
