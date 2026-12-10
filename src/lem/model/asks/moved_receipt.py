"""The receipt's write of a moved ask (`moved.py`): the one write that moves the questions it
carries (`docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`, task 2).

In the write that keeps the Inbox's receipt, each question it carries that still waits in the
session is withdrawn there, which owes the stop of each page of its ask that runs
(`owed.settled`), and a hold it carries stays as it is: its question now waits in the Inbox. A
question it carries that the owner answered between the freeze and the receipt gives the moved
question that answer, and owes its withdrawal in the Inbox with the words of where it came from
(`answer_owes.told`); so does a moved question an answer took before the receipt (a read of the
request that cleared the hold it carries, `moved_holds.py`). One the session no longer asks (its
question withdrawn, or the hold gone with no answer) is withdrawn in the Inbox. From the receipt
on, each question has one place.

A receipt whose keys the Inbox counted otherwise than the moved ask's questions moves nothing:
the owner's answers there would bind to the wrong questions. The moved ask is withdrawn whole,
with its withdrawal due, and each question it carries waits in the session as before.
"""

from collections import defaultdict
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import answer_owes, answering, moved, owed

if TYPE_CHECKING:
    from lem.records.ask_steps import Due
    from lem.records.asks import Answer, Ask, Question, State
    from lem.records.base import Moment
    from lem.records.task import Task

# The words of a withdrawal, and the part of its key that names why.
IN_SESSION = ("Moved to the owner's Inbox while he was away from the Mac", "moved")
CLOSED = ("No longer asked: the question was closed in the session", "closed")
UNREAD = (
    (
        "No longer asked here: the Inbox read the questions of this message otherwise than Lem, "
        "and they wait in the session"
    ),
    "unread",
)
WITHDRAWN = "withdrawn"
ANSWERED = "answered"
# What became of a question a moved ask carries: its state, and its answer when it has one.
type Fate = tuple[State, Answer | None]
# Where answers came from, and the questions they answered.
type Taken = tuple[str, list[Question]]
# By the id of each ask of the session, the numbers of its questions a receipt moves.
type Numbers = dict[str, set[int]]


def fate(task: Task, ask: Ask, key: str) -> Fate:
    """What became of the question `key` that `ask` carries: of an ask, its state and its
    answer now; of a hold, open while it still holds the task, else withdrawn."""
    if "/" not in key:
        held = moved.hold_carried(task, ask, key)
        return (answering.OPEN if held else WITHDRAWN), None
    found = moved.question_at(task, key)
    if found is None:
        return WITHDRAWN, None
    return found.state, found.answer


def after(question: Question, carried: Fate, now: Moment) -> Question:
    """The moved question, open at the receipt, after what became of the one it carries: with
    its answer, withdrawn, or still open."""
    state, answer = carried
    if question.state != answering.OPEN or state == answering.OPEN:
        return question
    if state == ANSWERED:
        return replace(question, state=ANSWERED, answer=answer)
    return replace(question, state=WITHDRAWN, withdrawn=now)


def moved_questions(task: Task, ask: Ask, now: Moment) -> Ask:
    """`ask` with each open question after what became of the one it carries."""
    fates = tuple(fate(task, ask, key) for key in ask.moved_from)
    pairs = zip(ask.questions, fates, strict=True)
    questions = tuple(after(one, found, now) for one, found in pairs)
    return replace(ask, questions=questions)


def sources(ask: Ask) -> dict[str, list[Question]]:
    """The questions of `ask` an answer from the session took, at the receipt or before it, by
    where it came from."""
    found: dict[str, list[Question]] = defaultdict(list)
    for one in ask.questions:
        if one.answer is not None and one.answer.source != "inbox":
            found[one.answer.source].append(one)
    return found


def answered_owed(ask: Ask, now: Moment) -> Ask:
    """`ask` owing the withdrawal in the Inbox of each question an answer from the session
    took, one for each source, with the words of where it came from."""
    for source, questions in sources(ask).items():
        ask = owed.owing(ask, taken_owed(ask, (source, questions), now))
    return ask


def taken_owed(ask: Ask, taken: Taken, now: Moment) -> Due | None:
    """The withdrawal in the Inbox of the questions of `ask` that an answer from one source
    took (`taken`), with the words of where it came from."""
    source, questions = taken
    lines = tuple(answering.taken(ask, one).line() for one in questions)
    numbers = tuple(one.number for one in questions)
    return owed.withdrawal(
        ask, numbers, (answer_owes.told(source, lines), ANSWERED), now
    )


def closed_owed(was: Ask, ask: Ask, now: Moment) -> Ask:
    """`ask` owing the withdrawal in the Inbox of each question the receipt found closed in
    the session."""
    numbers = tuple(
        one.number
        for before, one in zip(was.questions, ask.questions, strict=True)
        if before.state == answering.OPEN and one.state == WITHDRAWN
    )
    return owed.owing(ask, owed.withdrawal(ask, numbers, CLOSED, now))


def moved_numbers(task: Task, ask: Ask) -> Numbers:
    """By the id of each ask of the session, the numbers of its open questions that the open
    questions of `ask` carry."""
    found: Numbers = defaultdict(set)
    for one, key in zip(ask.questions, ask.moved_from, strict=True):
        carried = moved.question_at(task, key) if one.state == answering.OPEN else None
        if carried is not None and carried.state == answering.OPEN:
            found[key.partition("/")[0]].add(carried.number)
    return found


def session_withdrawn(ask: Ask, numbers: set[int] | None, now: Moment) -> Ask:
    """`ask` of the session with its questions `numbers` withdrawn there, and the stop of each
    of its pages that runs due; as it is with none."""
    if not numbers:
        return ask
    keep = frozenset(one.number for one in ask.questions) - numbers
    return owed.settled(ask, WITHDRAWN, IN_SESSION, now, keep)


def swapped(asks: tuple[Ask, ...], ask: Ask) -> tuple[Ask, ...]:
    """`asks` with `ask` in place of the ask of its id."""
    return tuple(ask if one.id == ask.id else one for one in asks)


def settled(task: Task, ask: Ask, keys: int, now: Moment) -> tuple[Ask, ...]:
    """The task's asks with `ask`, given its receipt; for a moved ask, the questions it carries
    moved, or, when the Inbox gave another number of keys (`keys`) than it holds questions,
    the moved ask withdrawn whole and nothing moved."""
    if not ask.moved_from:
        return swapped(task.asks, ask)
    if keys != len(ask.questions):
        return swapped(task.asks, owed.settled(ask, WITHDRAWN, UNREAD, now))
    numbers = moved_numbers(task, ask)
    owing = closed_owed(ask, answered_owed(moved_questions(task, ask, now), now), now)
    session = tuple(
        session_withdrawn(one, numbers.get(one.id), now) for one in task.asks
    )
    return swapped(session, owing)
