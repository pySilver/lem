"""The parts of a line of `questions.jsonl` that a write of a task's record gives: words on one
line, the seconds of a wait, and the decisions and answers that the write added."""

from typing import TYPE_CHECKING

from lem.records.decisions import Taken

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.questions import Answer, Question
    from lem.records.task import Task

# The longest words a line keeps (unmeasured estimate): a question or an answer, cut with "…".
LONGEST = 500


def one_line(*parts: str | None) -> str:
    """The parts that are given, on one line, at most `LONGEST` characters."""
    given = " ".join(filter(None, parts))
    said = " ".join(given.split())
    if len(said) <= LONGEST:
        return said
    cut = said[: LONGEST - 1]
    return f"{cut}…"


def seconds(since: datetime, until: datetime) -> int:
    """The whole seconds from `since` to `until`."""
    return max(0, int((until - since).total_seconds()))


def taken(before: Task, after: Task) -> list[Taken]:
    """The decisions the write added."""
    known = {one.id for one in before.decisions}
    found = (one for one in after.decisions if isinstance(one, Taken))
    return [one for one in found if one.id not in known]


def answered(before: Task, after: Task) -> list[tuple[Question, Answer]]:
    """The questions the write answered, each with its answer."""
    was = {one.id: one.answer for one in before.questions}
    return [
        (one, one.answer)
        for one in after.questions
        if one.answer is not None and was.get(one.id) is None
    ]
