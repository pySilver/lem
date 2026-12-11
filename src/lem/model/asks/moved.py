"""The moved ask: the open questions of a talk in the session carried to the task's thread in
the owner's Inbox while he is away from the Mac, as one message for the task
(`docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`, task 2, and its decision "A move
is a moved ask").

The moved ask is one new ask placed in the Inbox. It carries, in their order, each open question
of each open ask of the task placed in the session but the ask of a change of his, which is no
talk's and stays there, then the question of an owner's hold of a
request or an order put in a talk, which has no ask; its `moved_from` names, for each of its
questions in their order, the question it carries: `ASK/N`, or the hold's `on`. A hold is told
apart from a later one of the same wait by its moment: the hold it carries was put before the
moved ask was written. What becomes of a moved ask the Inbox has not taken is
`moved_unsent.py`'s.

The freeze keeps the moved ask on record before its send (`app/asks/moving.py`) and changes
nothing else: the asks it carries stay open in the session, a page over the session stays, and
the hold keeps its place. Only its receipt's write moves the questions (`moved_receipt.py`).
"""

from typing import TYPE_CHECKING

from lem.model.asks import made
from lem.records.base import Frozen
from lem.records.holds import OwnerHold

if TYPE_CHECKING:
    from lem.records.asks import Ask, Question
    from lem.records.task import Task

# The waits whose question an owner's hold itself carries, with no ask: a request and an order.
HOLDS = frozenset(("request", "order"))
OPEN = "open"
SESSION = "session"
WITHDRAWN = "withdrawn"


class Carried(Frozen, frozen=True, kw_only=True):
    """One open question of the session a moved ask carries: its key (`ASK/N`, or the hold's
    `on`), and for a question of an ask, the ask's id and the question's number."""

    key: str
    ask: str | None = None
    number: int | None = None


def of_asks(task: Task) -> tuple[Carried, ...]:
    """Each open question of each open ask of the task placed in the session, in their order;
    never one of a moved ask, nor the question of the ask of a change of his (`Ask.change`),
    which is no talk's: its Yes or No has a rule of its own (`model/asks/change_back.py`), so
    it stays in the session."""
    asks = (
        ask
        for ask in task.asks
        if ask.place == SESSION
        and not ask.moved_from
        and ask.change is None
        and made.waiting(ask)
    )
    return tuple(
        carried_of(ask, one.number)
        for ask in asks
        for one in ask.questions
        if one.state == OPEN
    )


def carried_of(ask: Ask, number: int) -> Carried:
    """The question `number` of `ask` as a move carries it."""
    key = f"{ask.id}/{number}"
    return Carried(key=key, ask=ask.id, number=number)


def ask_of(key: str) -> str:
    """The id of the ask of the key `ASK/N`; a hold's `on` as it is."""
    return key.partition("/")[0]


def owners(ask: Ask) -> tuple[tuple[int, str], ...]:
    """Each question's number of the moved ask `ask`, with the id of the ask whose question it
    carries, or the `on` of the hold it carries."""
    numbers = (one.number for one in ask.questions)
    owned = map(ask_of, ask.moved_from)
    return tuple(zip(numbers, owned, strict=True))


def held(task: Task) -> OwnerHold | None:
    """The owner's hold of a request or an order that waits in the session, or None."""
    hold = task.hold
    if isinstance(hold, OwnerHold) and hold.on in HOLDS and hold.place == SESSION:
        return hold
    return None


def carried(task: Task) -> tuple[Carried, ...]:
    """Each open question of the task's session a move carries, in its order: the questions of
    its asks, then the question of a request or an order hold."""
    hold = held(task)
    if hold is None:
        return of_asks(task)
    return (*of_asks(task), Carried(key=hold.on))


def waiting(task: Task) -> Ask | None:
    """The task's moved ask whose questions still wait, with or without its receipt; None when
    it has none."""
    found = [ask for ask in task.asks if ask.moved_from and made.waiting(ask)]
    return found[-1] if found else None


def pending(task: Task) -> Ask | None:
    """The task's moved ask that waits and that the Inbox has not taken yet, or None."""
    ask = waiting(task)
    return ask if ask is not None and ask.receipt is None else None


def held_back(ask: Ask) -> bool:
    """Whether `ask` is a moved ask withdrawn before the Inbox took it, whose withdrawal waits
    for its receipt: its send may have reached the Inbox before Lem lost the receipt, so it is
    sent again with its key, and its receipt puts the withdrawal due (`held.py`)."""
    has_held = ask.held_withdrawal is not None
    return bool(ask.moved_from) and ask.receipt is None and has_held


def question_at(task: Task, key: str) -> Question | None:
    """The question of the key `ASK/N` among the task's asks, or None."""
    ask_id, _, number = key.partition("/")
    found = (
        one
        for ask in task.asks
        if ask.id == ask_id
        for one in ask.questions
        if str(one.number) == number
    )
    return next(found, None)


def hold_carried(task: Task, moved: Ask, on: str) -> bool:
    """Whether the hold `on` that `moved` carries still holds the task: the same wait, put
    before the moved ask was written."""
    hold = task.hold
    if not isinstance(hold, OwnerHold) or hold.on != on:
        return False
    return hold.since <= moved.asked


def took_effect(ask: Ask) -> bool:
    """Whether `ask` is a moved ask whose receipt moved its questions: the Inbox took it, gave
    a key for each of its questions, and one of them was not withdrawn with no answer. A moved
    ask whose every question was withdrawn unanswered holds none of the questions it carries:
    its receipt moved nothing (it was withdrawn unsent and sent again for that receipt,
    `held_back`, or the receipt found each question it carries closed in the session), or each
    was withdrawn since."""
    keyed = all(one.key for one in ask.questions)
    if not ask.moved_from or ask.receipt is None or not keyed:
        return False
    return not all(
        one.state == WITHDRAWN and one.answer is None for one in ask.questions
    )


def carrier(task: Task, key: str) -> tuple[Ask, Question] | None:
    """The moved ask whose receipt moved the question `key` (`ASK/N` or a hold's `on`), and its
    question that carries it; None when no move took it."""
    found = (
        ask for ask in reversed(task.asks) if took_effect(ask) and key in ask.moved_from
    )
    ask = next(found, None)
    if ask is None:
        return None
    return ask, ask.questions[ask.moved_from.index(key)]
