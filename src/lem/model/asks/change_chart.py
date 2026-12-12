"""The chart on record of the criterion that a change of the owner's help names (task 1 of
`docs/plans/2026-12-12-explainers-for-criteria-and-merge-only.md`, criterion 3; decision 13 of
its record).

A criterion's chart is no part of its text (`model/criteria/digest.py`): the newest approval
keeps it beside the criterion, and a change names neither. A change names its criterion by its
number as the criteria stand after every earlier change of that approval
(`model/decisions/applied.py`), so the number is mapped back to the approved one through each
earlier change, the newest first: a criterion added before it moves it one down, and one removed
before it moves it one up. A criterion that a change added has no chart on record, and neither has
the change that adds one.
"""

from functools import reduce
from typing import TYPE_CHECKING

from lem.records.decisions import CriterionChanged

if TYPE_CHECKING:
    from lem.model.decisions.criterion import Asked
    from lem.records.task import Task

ADDED = "added"
REMOVED = "removed"


def before_change(number: int | None, change: CriterionChanged) -> int | None:
    """The number before `change` of the criterion at `number` after it; None for the
    criterion it added, and for none."""
    if number is None or change.how not in {ADDED, REMOVED}:
        return number
    if change.how == REMOVED:
        return number + int(number >= change.criterion)
    if number == change.criterion:
        return None
    return number - int(number > change.criterion)


def approved_number(number: int, changes: tuple[CriterionChanged, ...]) -> int | None:
    """The number in the approval of the criterion at `number` after `changes`, in their order;
    None for a criterion that one of them added."""
    return reduce(before_change, reversed(changes), number)


def earlier_of(task: Task, approval: int) -> tuple[CriterionChanged, ...]:
    """The changes on record of the criteria of the approval `approval`, in their order."""
    return tuple(
        one
        for one in task.decisions
        if isinstance(one, CriterionChanged) and one.approval == approval
    )


def chart_of(task: Task, asked: Asked) -> str | None:
    """The chart that the task's newest approval keeps under the criterion the change `asked`
    names; None when it keeps none, and for a change that adds a criterion."""
    approvals = task.criteria.approvals
    if not approvals or asked.how == ADDED:
        return None
    newest = approvals[-1]
    number = approved_number(asked.number, earlier_of(task, newest.number))
    charts = [one.chart for one in newest.criteria]
    return dict(enumerate(charts, start=1)).get(number or 0)
