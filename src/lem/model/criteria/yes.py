"""His yes to the wait of the criteria, as an approval answers it: his yes is written on the
wait's question in the same write as the approval, so that the first answer counts (the design's
part 3, "an answer carries the question's id and the digest it showed")."""

from typing import TYPE_CHECKING

from lem.model.criteria import waits
from lem.records.questions import Answer

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.task import Task


def answered_yes(task: Task, shown: str | None, now: datetime) -> Task:
    """The task whose wait for his yes is answered Yes, on its open question, or on one asked
    now when none was; a task whose criteria wait for nothing stays as it is."""
    if waits.hold_of(task) is None:
        return task
    question = waits.question_of(task) or waits.question(task, now, shown)
    said = Answer(option="yes", label="Yes", source="session", at=now)
    return waits.answered(task, question, said)
