"""The guesses a task that goes alone still owes: each question its going alone withdrew with no
recommended option, and no decision yet that names its ask and its number
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, decision 11 of the task).

The word withdraws such a question in the same write as the others and gives it to the session
for its own guess; `lem task show` lists it as `guesses_due` until the session logs that guess
with `lem decisions log SLUG --by lem`, its `why` naming the ask and the question as the picks'
do ("the task goes alone: ask ID, question N"), so a session that stopped loses no guess.
"""

import re
from typing import TYPE_CHECKING

from lem.model.asks import answering
from lem.records.decisions import Taken

if TYPE_CHECKING:
    from lem.records.asks import Ask, Question
    from lem.records.task import Task


def guessed(task: Task, ask: Ask, question: Question) -> bool:
    """Whether a decision of the task names the question's ask and its number."""
    asked = re.escape(ask.id)
    named = re.compile(rf"\bask {asked}, question {question.number}\b")
    whys = (one.why for one in task.decisions if isinstance(one, Taken))
    return any(named.search(why) for why in whys)


def due(task: Task) -> tuple[str, ...]:
    """Each question, by its key `ASK/N`, that the task's going alone withdrew with no
    recommended option and that no decision guessed yet; the criteria's ask owes none."""
    return tuple(
        answering.key_of(ask, question)
        for ask in task.asks
        if ask.criteria is None
        for question in ask.questions
        if question.went_alone
        and question.recommended is None
        and not guessed(task, ask, question)
    )
