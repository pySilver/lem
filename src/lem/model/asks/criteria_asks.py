"""The criteria's asks after the owner's answer to the criteria's wait: written by `lem criteria
approve` and `change --typed` with `--question ID` in the same write as his answer
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "The criteria answer"; decision 7 of the
plan's ladder).

The answer is the wait's question's, which holds it; each ask bound to that question that still
waits has its question marked answered, with no answer of its own, and owes the withdrawal of its
question in the Inbox, with an idempotency key of the ask and the answer, and the stop of each
page of it that still runs. So his answer, given anywhere, takes the criteria's question out of
the other places.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import answer_owes, made, owed

if TYPE_CHECKING:
    from lem.records.asks import Ask
    from lem.records.base import Moment
    from lem.records.task import Task


def answered_ask(ask: Ask, words: tuple[str, str], now: Moment) -> Ask:
    """`ask` with its question answered by the wait's answer, and what that owes; `words` are
    where the answer came from and the answer."""
    came, said = words
    told = answer_owes.told(came, (f"{ask.title}: {said}",))
    return owed.settled(ask, "answered", (told, "answered"), now)


def answered(task: Task, question: str, words: tuple[str, str], now: Moment) -> Task:
    """`task` with each ask bound to the criteria's question `question` that still waits
    answered, and what that owes."""
    asks = tuple(
        answered_ask(ask, words, now)
        if ask.criteria and ask.criteria.question == question and made.waiting(ask)
        else ask
        for ask in task.asks
    )
    return replace(task, asks=asks)
