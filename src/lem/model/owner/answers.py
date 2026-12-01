"""The owner's answer to a card of a task's session (`answers.py` and `board_model.answered_of`
on `main`): the one question a command answers on the record, for `lem ask` (`app/asking/ends.py`).

The first answer counts: a card answered once takes no second answer. An answer carries the
digest of the page he was shown, so an answer to a page that changed meanwhile is refused. An
answer that the board of Lem 0.4.6 took to a question of a hold waits for the task's session
until the session took it into effect, and the list of what waits does not show its row
(`taken_by_session`, a reader of the records of the release before).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.owner import answer_wait
from lem.model.task import owner_question

if TYPE_CHECKING:
    from lem.records.holds import OwnerHold
    from lem.records.questions import Answer, Question
    from lem.records.task import Task

# The ends of a card that its session gives after the task stopped waiting.
SESSION_ENDS = frozenset((("session", "closed"), ("session", "dismissed")))


def taken_by_session(asked: Question | None) -> bool:
    """Whether the current question's answer waits for the task's session to take it."""
    return asked is not None and asked.answer is not None and asked.took_effect is None


def answered_hold(task: Task, hold: OwnerHold) -> bool:
    """Whether his answer to the question of the hold waits for the task's session."""
    return taken_by_session(owner_question.current(task, hold))


def answer(task: Task, question_id: str, digest: str | None, given: Answer) -> Task:
    """The task with his answer to the card `question_id`, shown with `digest`; refused for a
    question the task does not hold, one that is no card or no longer waits, one answered
    already, a digest that is not the one the card shows, or an invalid option."""
    found = [one for one in task.questions if one.id == question_id]
    if not found:
        raise Refusal(
            "question",
            f"{task.slug} holds no question {question_id}",
            f"lem task show {task.slug} names the questions that wait",
        )
    asked = found[0]
    refusal = refused(task, asked, digest, given)
    if refusal is not None:
        raise refusal
    updated = replace(asked, answer=given)
    questions = tuple(
        updated if one.id == question_id else one for one in task.questions
    )
    return replace(task, questions=questions)


def refused(
    task: Task, asked: Question, digest: str | None, given: Answer
) -> Refusal | None:
    """Why an answer to `asked` may not count, or None."""
    why = why_refused(asked, digest)
    if why is not None:
        return Refusal("answered", why, "the owner reads the question as it is now")
    closed = answer_wait.why_closed(task, asked)
    if closed is not None and (given.source, given.option) not in SESSION_ENDS:
        return Refusal(
            "question",
            closed,
            f"lem task show {task.slug} names the questions that wait",
        )
    if given.option not in asked.options:
        choices = ", ".join(asked.options)
        return Refusal(
            "option",
            f"{given.option!r} is no option of {asked.id}",
            f"the owner chooses one of: {choices}",
        )
    return None


def why_refused(asked: Question, digest: str | None) -> str | None:
    """Why an answer may not count: answered already, or the page changed."""
    if asked.answer is not None:
        return f"{asked.id} was answered already: the first answer counts"
    if asked.digest is None or digest == asked.digest:
        return None
    return f"the text of {asked.id} changed after the owner saw it"
