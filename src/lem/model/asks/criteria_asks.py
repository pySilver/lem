"""The criteria's asks after the owner's answer to the criteria's wait: written by `lem criteria
approve` and `change --typed` with `--question ID` in the same write as his answer.

The wait keeps the answer. Mark its bound questions answered, stop their pages and withdraw them
in the Inbox with a key of the ask and answer. A typed answer thus closes a page too. `lem
criteria approve --file` and `change --typed` with no `--question` answer the wait that stands
(`standing`).

`lem criteria approve --alone` withdraws every outstanding criteria ask in the same write so a
question kept open by an old note cannot wait forever.

A moved ask that carries the criteria's question beside others (`moved.py`) is bound to the wait
too: the wait's answer settles only its question that carries the criteria's, and its other
questions wait for their own answers (`moved_criteria.apart`).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import answer_owes, made, moved_criteria, owed
from lem.model.criteria import waits as criteria_waits

if TYPE_CHECKING:
    from lem.records.asks import Ask
    from lem.records.base import Moment
    from lem.records.task import Task


# The questions of an ask that the criteria's answer leaves as they are.
type Keep = frozenset[int]


def answered_ask(
    ask: Ask, words: tuple[str, str], now: Moment, keep: Keep = owed.KEEP_NONE
) -> Ask:
    """`ask` with its question answered by the wait's answer, and what that owes; `words` are
    where the answer came from and the answer; the questions `keep` stay as they are, and those
    still open wait in the message after it."""
    came, said = words
    left = tuple(one for one in ask.questions if one.number in keep)
    told = answer_owes.told(
        came, (f"{ask.title}: {said}",), replace(ask, questions=left)
    )
    return owed.settled(ask, "answered", (told, "answered"), now, keep)


def answered(task: Task, question: str, words: tuple[str, str], now: Moment) -> Task:
    """`task` with each ask bound to the criteria's question `question` that still waits
    answered, and what that owes; of a moved ask, only its question that carries the
    criteria's."""
    asks = tuple(
        answered_ask(ask, words, now, moved_criteria.apart(task, ask))
        if ask.criteria and ask.criteria.question == question and made.waiting(ask)
        else ask
        for ask in task.asks
    )
    return replace(task, asks=asks)


def standing(task: Task) -> str | None:
    """The id of the question of the criteria's wait that stands, which its asks are bound to;
    None when the criteria wait for nothing."""
    question = criteria_waits.pending(task)
    return question.id if question else None


# The owner's line, and the part of the withdrawal's key, after an approval without him.
APPROVED_ALONE = (
    "No longer asked: the criteria were approved without you",
    "approved-alone",
)


def approved_alone(task: Task, now: Moment) -> Task:
    """`task` with each criteria's ask that still waits withdrawn, after an approval of the
    criteria without him, and what that owes."""
    asks = tuple(
        owed.settled(
            ask, "withdrawn", APPROVED_ALONE, now, moved_criteria.apart(task, ask)
        )
        if ask.criteria is not None and made.waiting(ask)
        else ask
        for ask in task.asks
    )
    return replace(task, asks=asks)
