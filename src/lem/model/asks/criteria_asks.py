"""The criteria's asks after the owner's answer to the criteria's wait: written by `lem criteria
approve` and `change --typed` with `--question ID` in the same write as his answer
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "The criteria answer"; decision 7 of the
plan's ladder).

The answer is the wait's question's, which holds it; each ask bound to that question that still
waits has its question marked answered, with no answer of its own, and owes the withdrawal of its
question in the Inbox, with an idempotency key of the ask and the answer, and the stop of each
page of it that still runs. So his answer typed in the terminal closes the criteria's page that
runs, and his answer on any source withdraws the question of an ask that the Inbox took (an ask
past his yes, or one of Lem 0.4.23). `lem criteria approve --file` and `change --typed` with no
`--question` answer the wait that stands (`standing`).

An approval of the criteria without him (`lem criteria approve --alone`) withdraws each criteria's
ask that still waits, in the same write as the approval, with "No longer asked: the criteria
were approved without you" and its withdrawal in the Inbox due: an ask that a note of his kept
open past "go alone" of Lem 0.4.26, and that the session kept as a direction or took on the fast
track, would wait in his Inbox for ever
(`docs/plans/2026-12-06-criteria-note-survives-go-alone.md`, task 1).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import answer_owes, made, owed, waits
from lem.model.criteria import waits as criteria_waits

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


def standing(task: Task) -> str | None:
    """The id of the question of the criteria's wait that stands, which its asks are bound to;
    None when the criteria wait for nothing."""
    hold = criteria_waits.hold_of(task)
    return None if hold is None else waits.wait_id(task, hold)


# The owner's line, and the part of the withdrawal's key, after an approval without him.
APPROVED_ALONE = (
    "No longer asked: the criteria were approved without you",
    "approved-alone",
)


def approved_alone(task: Task, now: Moment) -> Task:
    """`task` with each criteria's ask that still waits withdrawn, after an approval of the
    criteria without him, and what that owes."""
    asks = tuple(
        owed.settled(ask, "withdrawn", APPROVED_ALONE, now)
        if ask.criteria is not None and made.waiting(ask)
        else ask
        for ask in task.asks
    )
    return replace(task, asks=asks)
