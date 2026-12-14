"""The two parts of `learned.md` that hold the old task's approved criteria (`learned.py`;
question 15 of the plan talk of `docs/plans/2026-12-14-start-again-with-what-was-learned.md`, and
the decision 10 of that task's record).

"The criteria to propose" are the newest approval's, with each change after it that the owner
answered Yes to applied in order (`model/asks/change_ask.py`): the rulings "After his answer to a
breaker changes a criterion, he approves it on one small page" and "After he changes the criteria,
he approves the changed criteria again" make such a change his. Every other change after that
approval (the lead's, the personas', one whose Yes still waits or was never given, one with no
author on record) is a line of "Changed after his last yes, not approved by him", which the new
interview asks about one by one. A change and the change back that his No recorded are no change
(`change_answer.backs_of`): neither is applied nor listed.

A change names its criterion by its number among the criteria as they stood when it was
recorded, every change before it applied. The proposal leaves the changes he did not confirm out,
so each criterion is followed through every change in order, with its text in the proposal beside
it: a change he confirmed moves both, any other moves only the criteria as recorded. A change
whose number names no criterion there changes nothing of the proposal.
"""

from typing import TYPE_CHECKING, NamedTuple

from lem.model.asks import change_answer, change_ask
from lem.model.criteria import digest
from lem.model.decisions.asked_change import changes_of
from lem.records.owner_word import shown

if TYPE_CHECKING:
    from lem.records.approvals import Approval
    from lem.records.decisions import CriterionChanged
    from lem.records.task import Task


class Followed(NamedTuple):
    """One criterion followed through the changes: its text in the proposal, None when it is
    not in it, and whether it is still among the criteria as recorded."""

    proposed: str | None
    recorded: bool


def confirmed(task: Task, change: CriterionChanged) -> bool:
    """Whether the owner answered Yes to an ask of `change`."""
    for ask in change_answer.asks_of(task, change):
        answer = ask.questions[0].answer if ask.questions else None
        if answer is not None and answer.picked == (change_ask.CONFIRMED,):
            return True
    return False


def index_of(criteria: list[Followed], number: int, *, added: bool) -> int | None:
    """Where criterion `number` of the criteria as recorded is in `criteria`, or, for an
    added one, where it goes; None when there is no such place."""
    places = [index for index, one in enumerate(criteria) if one.recorded]
    if added and number == len(places) + 1:
        return len(criteria)
    if 1 <= number <= len(places):
        return places[number - 1]
    return None


def followed(
    criteria: list[Followed], change: CriterionChanged, *, his: bool
) -> list[Followed]:
    """The criteria after `change`: the proposal takes its text only when it is `his`."""
    index = index_of(criteria, change.criterion, added=change.how == "added")
    if index is None:
        return criteria
    now = change.now or ""
    kept = list(criteria)
    if change.how == "added":
        kept.insert(index, Followed(now if his else None, recorded=True))
        return kept
    before = kept[index].proposed
    if change.how == "changed":
        kept[index] = Followed(now if his else before, recorded=True)
    else:
        kept[index] = Followed(None if his else before, recorded=False)
    return kept


def current(task: Task, approval: Approval) -> tuple[CriterionChanged, ...]:
    """The changes made after `approval`, a change and its change back left out."""
    backs = change_answer.backs_of(task)
    paired = set(backs) | {back.id for back in backs.values()}
    return tuple(
        one
        for one in changes_of(task)
        if one.approval == approval.number and one.id not in paired
    )


def proposed(task: Task, approval: Approval) -> tuple[str, ...]:
    """The criteria of `approval` with each change of them that the owner answered Yes to,
    each criterion's sentence and the steps of its case, one to a line."""
    criteria = [Followed(digest.whole(one), recorded=True) for one in approval.criteria]
    for change in current(task, approval):
        criteria = followed(criteria, change, his=confirmed(task, change))
    return tuple(one.proposed for one in criteria if one.proposed is not None)


def asked_of(task: Task, change: CriterionChanged) -> str:
    """The decision that led to a change, and where the owner's Yes or No on it stands."""
    made = f"after decision {change.decision}"
    if change_answer.waits(task, change):
        return f"{made}; his Yes or No on it waits"
    if change_answer.unconfirmed(task, change):
        return f"{made}; his Yes or No on it was asked and not given"
    return made


def who_of(task: Task, change: CriterionChanged) -> str:
    """Who made a change that the owner did not confirm."""
    if change.decision is not None:
        return asked_of(task, change)
    if change.by == "personas":
        return f"by the personas: {change.said}" if change.said else "by the personas"
    return "by the lead" if change.by == "lead" else "by no one on record"


def changed_line(task: Task, change: CriterionChanged) -> str:
    """One change the owner did not confirm: its criterion, its texts, why and who."""
    was = change_ask.flat(change.was)
    now = change_ask.flat(change.now)
    texts = {
        "added": f'added "{now}"',
        "removed": f'removed, was "{was}"',
        "changed": f'was "{was}", now "{now}"',
    }[change.how]
    when = shown(change.at)
    why = change_ask.flat(change.why)
    return (
        f"Criterion {change.criterion}, {texts}. Why: {why}. Who: {who_of(task, change)}, "
        f"at {when}."
    )


def unconfirmed(task: Task, approval: Approval) -> tuple[str, ...]:
    """The line of each change after `approval` that the owner did not answer Yes to."""
    return tuple(
        changed_line(task, change)
        for change in current(task, approval)
        if not confirmed(task, change)
    )
