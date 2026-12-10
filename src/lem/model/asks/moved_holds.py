"""The answer to the question of a request or an order hold that a moved ask carries
(`moved.py`; `docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`, task 2).

The session takes the owner's answer to such a hold as it takes his typed answer to it: with the
read of the request (`model/task/read.py`), which clears the hold or puts another. That read is
his answer to the moved question that carries the hold, written in the same write: the question
is answered with the read's words, from the terminal. When the Inbox took the moved ask, its
withdrawal in the Inbox is due at once, so he answers nothing twice; before that, the receipt's
write owes it (`moved_receipt.py`). A moved question answered before, in the Inbox, records
nothing again.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import answer_owes, answering, kept, moved
from lem.model.asks.picked import Pick
from lem.records.holds import OwnerHold

if TYPE_CHECKING:
    from lem.records.asks import Ask
    from lem.records.base import Moment
    from lem.records.task import Task

TYPED = "typed"


def carried_question(ask: Ask, on: str) -> int | None:
    """The number of the open question of the moved ask `ask` that carries the hold `on`, or
    None."""
    if on not in ask.moved_from:
        return None
    question = ask.questions[ask.moved_from.index(on)]
    return question.number if question.state == answering.OPEN else None


def answered_ask(ask: Ask, number: int, words: str, now: Moment) -> Ask:
    """`ask` with its question `number` answered by the read's `words`, typed in the terminal,
    and what that owes."""
    came = (TYPED, now, None)
    done = answering.applied(ask, (Pick(number=number, words=words),), came)
    return answer_owes.owes(done, came, ()).ask


def answered(before: Task, after: Task, words: str, now: Moment) -> Task:
    """`after`, the task as a read of its request left it, with the moved question that carried
    the hold of `before` answered by the read's `words`, when the read cleared that hold or put
    another; as it is otherwise."""
    hold = before.hold
    ask = moved.waiting(before)
    if not isinstance(hold, OwnerHold) or ask is None or after.hold == hold:
        return after
    if not moved.hold_carried(before, ask, hold.on):
        return after
    number = carried_question(ask, hold.on)
    if number is None:
        return after
    done = answered_ask(ask, number, words, now)
    return replace(after, asks=kept.placed(after.asks, done))
