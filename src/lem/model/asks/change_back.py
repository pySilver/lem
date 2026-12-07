"""The owner's No on a criterion that his help on a breaker changed (`change_ask.py`; criterion 9
of `docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`): the write that records his
No records the change back in the same write, a change of the same criterion from its text after
to its text before, with the same decision. Whatever the answer's source (a line typed in the
session, a page, the Inbox), it passes the one write of an answer (`app/asks/taking.py`).

The pull request shows a change and the change back as no change (`app/landing/pr_changes.py`),
which `backs_of` finds by their texts and their decision.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.model.asks import change_ask, kept
from lem.model.decisions import book, criterion
from lem.records.decisions import CriterionChanged

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.records.asks import Answer, Ask
    from lem.records.record import Record
    from lem.records.task import Task

# The kind of change that undoes each kind.
BACK: Mapping[criterion.How, criterion.How] = MappingProxyType(
    {"changed": "changed", "added": "removed", "removed": "added"}
)


def change_of(task: Task, ask: Ask) -> CriterionChanged | None:
    """The change the ask `ask` asks about, none for any other ask."""
    changed = (one for one in task.decisions if isinstance(one, CriterionChanged))
    return next((one for one in changed if one.id == ask.change), None)


def said_no(before: Ask, after: Ask) -> Answer | None:
    """The owner's first answer to the question of `before`, which `after` holds, when it is
    No; None otherwise."""
    if not before.questions or not after.questions:
        return None
    if before.questions[0].answer is not None:
        return None
    answer = after.questions[0].answer
    if answer is None or answer.picked != (change_ask.REFUSED,):
        return None
    return answer


def back_of(change: CriterionChanged, ask: Ask) -> criterion.Asked:
    """The change back of `change`, after the owner's No to the ask `ask`."""
    number = change.criterion
    return criterion.Asked(
        how=BACK[change.how],
        number=number,
        was=change.now,
        now=change.was,
        why=f"the owner answered No to the change of criterion {number} (ask {ask.id})",
        decision=change.decision,
    )


def answered(record: Record, *, before: Ask, after: Ask) -> Record:
    """The record with the ask `after`, the answer written into `before`, and, when it records
    the owner's No to a change of his, the change back in the same write, at the moment of his
    answer; a task that ended keeps its criteria as they are."""
    record = kept.kept(record, after)
    change = change_of(record.task, before)
    if change is None or record.task.status in book.ENDED:
        return record
    answer = said_no(before, after)
    if answer is None:
        return record
    return criterion.recorded(record, asked=back_of(change, before), now=answer.at)


def reverses(change: CriterionChanged, later: CriterionChanged) -> bool:
    """Whether `later` records `change` back: after it, the same criterion and decision, the
    kind that undoes it, and its texts the other way round."""
    if change.decision is None or later.id <= change.id:
        return False
    kinds = (later.how, later.criterion, later.decision)
    undone = (BACK[change.how], change.criterion, change.decision)
    sides = (change_ask.flat(later.was), change_ask.flat(later.now))
    return kinds == undone and sides == (
        change_ask.flat(change.now),
        change_ask.flat(change.was),
    )


def backs_of(changes: tuple[CriterionChanged, ...]) -> dict[int, CriterionChanged]:
    """Each change that a later one records back, by its number, with that later one; each
    change pairs once."""
    found: dict[int, CriterionChanged] = {}
    for change in changes:
        taken = set(found) | {one.id for one in found.values()}
        free = (one for one in changes if one.id not in taken)
        later = next((one for one in free if reverses(change, one)), None)
        if later is not None and change.id not in taken:
            found[change.id] = later
    return found


def unconfirmed(task: Task, change: CriterionChanged) -> bool:
    """Whether the owner's Yes or No on `change` is asked and not on record."""
    asks = (ask for ask in task.asks if ask.change == change.id)
    return any(
        all(question.state != "answered" for question in ask.questions) for ask in asks
    )
