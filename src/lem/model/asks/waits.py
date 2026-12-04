"""The waits for the owner that no ask carries: an open card question that the release before
wrote in `Task.questions` and no ask replaced, and the owner's hold of the interview or of the
criteria with no ask open for it (`docs/plans/2026-12-04-questions-on-plannotator.md`, "A wait
from the release before").

The session asks each again as an ask: a card question with `lem ask put --replaces ID`, which
the ask keeps, so the card reads as replaced; the criteria with an ask bound to the wait's
question by its id; the interview with an ask of its questions. The old question stays in the
record as the release before wrote it.
"""

from typing import TYPE_CHECKING, Literal, cast

from lem.model.asks import made
from lem.model.criteria import waits as criteria_waits
from lem.model.task import owner_question
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.records.holds import OwnerHold
    from lem.records.questions import Question
    from lem.records.task import Task

CARD = "card"


class Wait(Frozen, frozen=True, kw_only=True):
    """One wait with no ask: a card, the interview or the criteria; the id of its question, its
    words and its options."""

    kind: Literal["card", "interview", "criteria"]
    question: str
    words: str
    options: tuple[str, ...] = ()


def open_card(question: Question, replaced: set[str | None]) -> bool:
    """Whether `question` is a card with no answer that no ask replaced."""
    unanswered = question.topic == CARD and question.answer is None
    return unanswered and question.id not in replaced


def cards(task: Task) -> tuple[Wait, ...]:
    """Each open card question that no ask replaced."""
    replaced = {ask.replaces for ask in task.asks}
    return tuple(
        Wait(
            kind=CARD,
            question=question.id,
            words=question.question,
            options=question.options,
        )
        for question in task.questions
        if open_card(question, replaced)
    )


def wait_id(task: Task, hold: OwnerHold) -> str:
    """The id of the question of the criteria's wait that stands: the one recorded, else the
    one its hold names (`model/criteria/waits.py`)."""
    recorded = criteria_waits.question_of(task)
    if recorded is not None:
        return recorded.id
    return owner_question.key_of(criteria_waits.TOPIC, task.slug, hold.since)


def covered(task: Task, hold: OwnerHold, named: str) -> bool:
    """Whether an ask that waits carries the hold: for the criteria, one bound to the wait's
    question `named`; for the interview, any."""
    asking = [ask for ask in task.asks if made.waiting(ask)]
    if hold.on != "criteria":
        return bool(asking)
    return any(ask.criteria and ask.criteria.question == named for ask in asking)


def held(task: Task) -> Wait | None:
    """The owner's hold of the interview or the criteria when no ask is open for it: for the
    criteria, an ask bound to the wait's question; for the interview, any ask that waits."""
    hold = criteria_waits.hold_of(task)
    if hold is None:
        return None
    named = wait_id(task, hold)
    if covered(task, hold, named):
        return None
    options = criteria_waits.OPTIONS if hold.on == "criteria" else ()
    kind = cast("Literal['interview', 'criteria']", hold.on)
    return Wait(kind=kind, question=named, words=hold.line, options=options)


def unasked(task: Task) -> tuple[Wait, ...]:
    """Every wait of the task that no ask carries: the hold first, then the cards."""
    hold = held(task)
    return (*((hold,) if hold else ()), *cards(task))
