"""The owner's No on a criterion that his help on a breaker changed (`change_ask.py`; criterion 9
of `docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`): the write that records his
No records the change back in the same write, a change of the same criterion from its text after
to its text before, with the same decision, and Lem's question of what the criterion should say
instead, in the place of the change's ask (`change_follow.py`). Whatever the answer's source (a
line typed in the session, a page, the Inbox), it passes the one write of an answer
(`app/asks/taking.py`).

The change back names the criterion by its number as the criteria stand at his answer
(`model/decisions/asked_change.py`): a later change that added or removed a criterion before it
moves it, and while his Yes or No waits no other change of that criterion is recorded. His answer
is recorded whatever happens; when the criteria were approved again after the change, the change
is of criteria that no longer stand, and nothing is written back.

The pull request shows a change and the change back as no change (`app/landing/pr_changes.py`),
which `backs_of` finds by their texts and their decision.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import change_ask, kept
from lem.model.decisions import book, criterion
from lem.model.decisions.asked_change import change_of, number_at, standing

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.records.asks import Answer, Ask
    from lem.records.decisions import CriterionChanged
    from lem.records.record import Record
    from lem.records.task import Task

# A change of his, its criterion's number as the criteria stand, and his No to it.
type Backed = tuple[CriterionChanged, int, Answer]
# The kind of change that undoes each kind.
BACK: Mapping[criterion.How, criterion.How] = MappingProxyType(
    {"changed": "changed", "added": "removed", "removed": "added"}
)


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


def back_of(change: CriterionChanged, ask: Ask, number: int) -> criterion.Asked:
    """The change back of `change`, after the owner's No to the ask `ask`, of the criterion at
    `number` in the criteria as they stand."""
    return criterion.Asked(
        how=BACK[change.how],
        number=number,
        was=change.now,
        now=change.was,
        why=f"the owner answered No to the change of criterion {number} (ask {ask.id})",
        decision=change.decision,
    )


def backed(record: Record, before: Ask, after: Ask) -> Backed | None:
    """The change, its criterion's number as the criteria stand and the owner's No, when the
    ask `after`, the answer written into `before`, records his No to a change of his that the
    write records back; None for any other answer, for a task that ended, and for criteria
    approved again after the change."""
    change = change_of(record.task, before)
    if change is None or record.task.status in book.ENDED:
        return None
    answer = said_no(before, after)
    number = standing(record.task, change)
    if answer is None or number is None:
        return None
    return change, number, answer


def answered(
    record: Record, *, before: Ask, after: Ask, follow: Ask | None = None
) -> Record:
    """The record with the ask `after`, the answer written into `before`, and, when it records
    the owner's No to a change of his, the change back in the same write, at the moment of his
    answer, with Lem's question `follow` of what the criterion should say instead in the place
    of `before` (`change_follow.py`); a task that ended, or criteria approved again after the
    change, keep the criteria as they are and take no question."""
    record = kept.kept(record, after)
    found = backed(record, before, after)
    if found is None:
        return record
    change, number, answer = found
    record = criterion.recorded(
        record, asked=back_of(change, before, number), now=answer.at
    )
    if follow is None:
        return record
    return kept.kept(record, replace(follow, place=before.place))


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


def backs_of(changes: tuple[CriterionChanged, ...]) -> dict[int, CriterionChanged]:
    """Each change that a later one records back, by its number, with that later one; each
    change pairs once."""
    found: dict[int, CriterionChanged] = {}
    for change in changes:
        taken = set(found) | {one.id for one in found.values()}
        free = (one for one in changes if one.id not in taken)
        later = next((one for one in free if reverses(change, one, changes)), None)
        if later is not None and change.id not in taken:
            found[change.id] = later
    return found


def unconfirmed(task: Task, change: CriterionChanged) -> bool:
    """Whether the owner's Yes or No on `change` is asked and not on record."""
    asks = (ask for ask in task.asks if ask.change == change.id)
    return any(
        all(question.state != "answered" for question in ask.questions) for ask in asks
    )
