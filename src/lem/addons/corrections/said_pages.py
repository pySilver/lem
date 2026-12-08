"""The owner's answers on Lem's own question pages, from the records of the repository's tasks,
for `lem corrections said`.

A page of an ask (`lem ask page SLUG ID`) records each answer in the task's record, an
`records/asks.py:Answer` with `source` `page`, beside its question's prompt
(`app/asks/page_took.py`); the answer on the criteria's page is the criteria wait's
`records/questions.py:Answer` with `came` `page` and its option's label
(`app/asks/criteria_took.py:from_page`). His notes on the criteria's page are Plannotator's, and
the notes reader lists each (`adapters/plannotator_notes.py`): the wait keeps none with his Yes,
and a note it keeps with his No is one of those, so it is left out here. A note with no pick on
an ask's page answers nothing, so no record holds it, and the notes reader lists it too. An
answer that came from the Inbox or the terminal is left out: the readers of those channels hold
its words.
"""

from datetime import UTC, datetime
from itertools import chain
from typing import TYPE_CHECKING

from lem.ports.said import Said, answer_text

if TYPE_CHECKING:
    from collections.abc import Iterator

    from lem.records.asks import Answer, Question
    from lem.records.base import Moment
    from lem.records.questions import Answer as WaitAnswer
    from lem.records.questions import Question as Waited
    from lem.records.record import Record
    from lem.records.task import Task

PAGE = "page"

type Records = tuple[Record, ...]


def pages_heard(records: Records, since: Moment | None) -> tuple[Said, ...]:
    """His answers on Lem's pages of the tasks of `records` since `since` (all with None)."""
    tasks = [record.task for record in records]
    found = [
        *chain.from_iterable(map(asked_in, tasks)),
        *chain.from_iterable(map(waited_in, tasks)),
    ]
    floor = since or datetime.min.replace(tzinfo=UTC)
    return tuple(said for said in found if said.at >= floor)


def asked_in(task: Task) -> Iterator[Said]:
    """Each answer on a page of Lem's to a question of the task's asks."""
    for ask in task.asks:
        for question in ask.questions:
            if question.answer and question.answer.source == PAGE:
                yield of_ask(task.slug, question, question.answer)


def waited_in(task: Task) -> Iterator[Said]:
    """The answer on Lem's criteria's page to the task's criteria's wait."""
    for asked in task.questions:
        if asked.answer and asked.answer.came == PAGE:
            yield of_wait(task.slug, asked, asked.answer)


def of_ask(slug: str, question: Question, answer: Answer) -> Said:
    """The entry of his answer `answer` to the question `question` of an ask: the labels he
    picked, or his words for a question in words, and his note."""
    words = None if answer.picked else answer.words
    text = answer_text(question.prompt, answer.picked, words, answer.note)
    return Said(channel=PAGE, at=answer.at, text=text, task=slug)


def of_wait(slug: str, asked: Waited, given: WaitAnswer) -> Said:
    """The entry of his answer on the criteria's page: the option's label."""
    text = answer_text(asked.question, (given.label,))
    return Said(channel=PAGE, at=given.at, text=text, task=slug)
