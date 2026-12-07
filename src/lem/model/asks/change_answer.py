"""The owner's answer on a criterion that his help on a breaker changed, as the pull request and
green read it (`change_ask.py`, `change_back.py`; `docs/plans/2026-12-07-change-ask-five-gaps.md`,
criteria 3 and 4, decision 3).

A change and its change back are no change (`backs_of`), paired only by the record the write of his
No made (`change_back.answered`): its reason names his ask, and its moment is his No's, beside its
texts and its decision. A change of the same criterion back to its text that a session records
itself, after his Yes or while his answer waits, keeps its own line and its own reason. His Yes or
No on it is not on record while an ask of it has no answer (`unconfirmed`), which keeps the request
from green. It waits only while a question of the ask is still open (`waits`), the one wait that
`asked_change.changeable` reads too (`made.waiting`); an ask the session withdrew with no answer
leaves the change unconfirmed in its own words, and lets a new change of its criterion through.
"""

from typing import TYPE_CHECKING

from lem.model.asks import change_ask, made
from lem.model.asks.change_back import BACK, back_why, refused
from lem.model.decisions.asked_change import changes_of, number_at

if TYPE_CHECKING:
    from lem.records.asks import Ask
    from lem.records.decisions import CriterionChanged
    from lem.records.task import Task


def reverses(
    change: CriterionChanged,
    later: CriterionChanged,
    changes: tuple[CriterionChanged, ...],
) -> bool:
    """Whether `later` records `change` back: after it, of the same approved criteria, the same
    criterion as the changes of `changes` between the two moved it and the same decision, the
    kind that undoes it, and its texts the other way round."""
    if change.decision is None or later.id <= change.id:
        return False
    if later.approval != change.approval:
        return False
    number = number_at(change, changes, later.id)
    kinds = (later.how, later.criterion, later.decision)
    undone = (BACK[change.how], number, change.decision)
    sides = (change_ask.flat(later.was), change_ask.flat(later.now))
    return kinds == undone and sides == (
        change_ask.flat(change.now),
        change_ask.flat(change.was),
    )


def asks_of(task: Task, change: CriterionChanged) -> tuple[Ask, ...]:
    """The asks of the owner's Yes or No on `change`."""
    return tuple(ask for ask in task.asks if ask.change == change.id)


def wrote_back(ask: Ask, later: CriterionChanged) -> bool:
    """Whether `later` is the record that the write of the owner's No to `ask` made: its
    reason names that ask, and its moment is his No's (`change_back.answered`)."""
    answer = refused(ask)
    if answer is None or later.at != answer.at:
        return False
    return later.why == back_why(later.criterion, ask)


def paired(task: Task, change: CriterionChanged, later: CriterionChanged) -> bool:
    """Whether `later` is the change back of `change` that the write of the owner's No to an
    ask of it recorded."""
    if not reverses(change, later, changes_of(task)):
        return False
    return any(wrote_back(ask, later) for ask in asks_of(task, change))


def backs_of(task: Task) -> dict[int, CriterionChanged]:
    """Each change of the task that the write of the owner's No recorded back, by its number,
    with its change back; each change pairs once."""
    changes = changes_of(task)
    found: dict[int, CriterionChanged] = {}
    for change in changes:
        taken = set(found) | {one.id for one in found.values()}
        later = next(
            (
                one
                for one in changes
                if one.id not in taken and paired(task, change, one)
            ),
            None,
        )
        if later is not None and change.id not in taken:
            found[change.id] = later
    return found


def unconfirmed(task: Task, change: CriterionChanged) -> bool:
    """Whether the owner's Yes or No on `change` is asked and not on record: it waits
    (`waits`), or each question of an ask of it was withdrawn with no answer of his."""
    return any(
        all(question.state != "answered" for question in ask.questions)
        for ask in asks_of(task, change)
    )


def waits(task: Task, change: CriterionChanged) -> bool:
    """Whether the owner's Yes or No on `change` is asked and waits: a question of one of its
    asks is still open (`made.waiting`)."""
    return any(made.waiting(ask) for ask in asks_of(task, change))
