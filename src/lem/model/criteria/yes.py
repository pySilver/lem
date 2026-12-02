"""His yes to the wait of the criteria, as an approval answers it: his yes is written on the
wait's question in the same write as the approval, so that the first answer counts (the design's
part 3, "an answer carries the question's id and the digest it showed")."""

from typing import TYPE_CHECKING

from lem.model.criteria import waits
from lem.records.questions import Answer

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.task import Task


def answered_yes(
    task: Task, shown: str | None, now: datetime, *, words: str | None = None
) -> Task:
    """The task whose wait for his yes is answered Yes, on its open question, or on one asked
    now when none was, with his words when the yes is a change he worded; a task whose
    criteria wait for nothing stays as it is, and so does his No on record, whose note was the
    change his words approve: the first answer counts."""
    if waits.hold_of(task) is None or (words and waits.said_no(task)):
        return task
    question = waits.question_of(task) or waits.question(task, now, shown)
    said = Answer(option="yes", label="Yes", note=words, source="session", at=now)
    return waits.answered(task, question, said)
