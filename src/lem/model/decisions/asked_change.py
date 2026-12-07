"""A change of a criterion whose Yes or No the owner was asked, after his help on a breaker led to
it (`model/asks/change_ask.py`; criterion 9 of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`).

His answer is about that criterion, so two facts follow it while the criteria change on. Its
number as the criteria stand (`standing`): a later change that added or removed a criterion
before it moves it, and the change back of his No names it there (`model/asks/change_back.py`).
And while his answer waits, no other change or removal of that criterion is recorded
(`changeable`, which every write of a criterion change runs): it is the work that needs his
answer, and only that work waits.
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.asks import made
from lem.records.decisions import CriterionChanged

if TYPE_CHECKING:
    from lem.model.decisions.criterion import Asked
    from lem.records.asks import Ask
    from lem.records.task import Task

ADDED = "added"
REMOVED = "removed"


def change_of(task: Task, ask: Ask) -> CriterionChanged | None:
    """The change the ask `ask` asks about, none for any other ask."""
    changed = (one for one in task.decisions if isinstance(one, CriterionChanged))
    return next((one for one in changed if one.id == ask.change), None)


def changes_of(task: Task) -> tuple[CriterionChanged, ...]:
    """Each change of a criterion of the task, in the order of the record."""
    return tuple(one for one in task.decisions if isinstance(one, CriterionChanged))


def between(
    change: CriterionChanged, changes: tuple[CriterionChanged, ...], until: int | None
) -> tuple[CriterionChanged, ...]:
    """The changes of `changes` of the same approved criteria recorded after `change`, and
    before the one numbered `until` when it is given, in their order."""
    after = (
        one for one in changes if one.approval == change.approval and one.id > change.id
    )
    if until is None:
        return tuple(after)
    return tuple(one for one in after if one.id < until)


def moved(number: int, later: CriterionChanged, *, gone: bool) -> int | None:
    """The number of a criterion at `number` after the change `later`, or of the place of one
    that is `gone` (removed); None when `later` changed or removed that criterion itself."""
    if later.how == ADDED and later.criterion <= number:
        return number + 1
    if later.how == REMOVED and later.criterion < number:
        return number - 1
    if later.criterion == number and not gone:
        return None
    return number


def number_at(
    change: CriterionChanged,
    changes: tuple[CriterionChanged, ...],
    until: int | None = None,
) -> int | None:
    """The number of the criterion of `change`, or of the place a removed one goes back to,
    after each later change of `changes` before the one numbered `until`; None when one of
    them changed or removed it."""
    number = change.criterion
    for later in between(change, changes, until):
        found = moved(number, later, gone=change.how == REMOVED)
        if found is None:
            return None
        number = found
    return number


def standing(task: Task, change: CriterionChanged) -> int | None:
    """The number that the criterion of `change` has in the criteria as they stand, or the
    place a removed one goes back to; None when a later change changed or removed it, or the
    criteria were approved again after it."""
    approvals = task.criteria.approvals
    if not approvals or approvals[-1].number != change.approval:
        return None
    return number_at(change, changes_of(task))


def changeable(task: Task, asked: Asked) -> None:
    """Refuse a change or a removal of a criterion whose change by the owner's help waits for
    his Yes or No: only that criterion's work waits, and his answer is about its text."""
    if asked.how == ADDED:
        return
    for ask in task.asks:
        change = change_of(task, ask)
        if change is None or change.how == REMOVED or not made.waiting(ask):
            continue
        if standing(task, change) == asked.number:
            raise Refusal(
                "criterion-asked",
                f"criterion {asked.number} waits for the owner's Yes or No on his change of it "
                f"(ask {ask.id}), so no other change of it is recorded",
                f"lem ask show {task.slug} gives his question; once he answers, record the "
                "change against the criteria as they stand then",
            )
