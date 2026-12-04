"""The owner's answer to the question of a task's hold, as the task's session takes it (`answers.py`
and `board_model.answered_of` on `main`). His No to the criteria's wait, typed in the task's
session, waits for that session (or the one after it) to take it into effect, and the list of
what waits does not show its row (`taken_by_session`).
"""

from typing import TYPE_CHECKING

from lem.model.task import owner_question

if TYPE_CHECKING:
    from lem.records.holds import OwnerHold
    from lem.records.questions import Question
    from lem.records.task import Task


def taken_by_session(asked: Question | None) -> bool:
    """Whether the current question's answer waits for the task's session to take it."""
    return asked is not None and asked.answer is not None and asked.took_effect is None


def answered_hold(task: Task, hold: OwnerHold) -> bool:
    """Whether his answer to the question of the hold waits for the task's session."""
    return taken_by_session(owner_question.current(task, hold))
