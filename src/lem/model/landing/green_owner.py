"""The reasons of green that the owner's absence gives (`main:land.not_green`): criteria
nobody approved or approved without him, and each decision of his taken by the dialectic, by
experts that did not settle it by `branch.one_lab`, left unsettled, or taken by time when he
did not answer a card (`model/owner/pick.py`).

`branch.one_lab` comes from the landing's world. A read with no world (the owner list, the
board's duties) takes what the proposal on record says, as `merge_careful.setting` does for
`branch.careful`: its reasons name a decision that experts of one lab settled only where the
setting said `owner`."""

from typing import TYPE_CHECKING

from lem.model.decisions import experts
from lem.model.landing import green_words
from lem.model.owner import picked
from lem.model.owner.pick import minutes
from lem.records.decisions import Taken
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.record import Record
    from lem.records.task import Task

UNSETTLED = "the lead's pick, which no level of the ladder settled"
ONE_FAMILY = ", which no two model families settled"


def approval(task: Task) -> tuple[str, ...]:
    """The reason of the approval: none, or the newest made without him."""
    approvals = task.criteria.approvals
    if not approvals:
        return ("nobody approved the criteria",)
    newest = approvals[-1]
    if newest.by != "alone":
        return ()
    someone = task.shape is not None and task.shape.someone_else
    if task.mode == "alone" or not someone:
        how = "while the task ran without the owner"
    else:
        how = "without the owner, since someone else wrote the request"
    day = newest.at.date().isoformat()
    return (
        f"the owner did not approve the criteria: they were approved on {day} {how}",
    )


def decided(decision: Taken) -> str:
    """A decision of his taken without him, as a reason; a pick by time names how long its
    card waited and its event's document."""
    taken = green_words.taken_by(decision)
    who = UNSETTLED if decision.unsettled else f"by {taken}"
    if decision.by == "experts":
        who += ONE_FAMILY
    if decision.waited is not None:
        who = (
            f"by Lem after its card waited {minutes(decision.waited)} with no answer; the "
            f"owner reads {picked.document(decision)} and rules"
        )
    what = f'({decision.what}): "{decision.chose}"'
    return f"decision {decision.id} was taken without the owner {what}, {who}"


def decisions(task: Task, one_lab: experts.OneLab) -> tuple[str, ...]:
    """Each decision of his taken by the dialectic, by experts that did not settle it by
    `one_lab`, left unsettled, or taken by time."""
    return tuple(
        decided(decision)
        for decision in task.decisions
        if isinstance(decision, Taken) and green_words.without_him(decision, one_lab)
    )


def said(task: Task, reasons: tuple[str, ...]) -> experts.OneLab:
    """What `branch.one_lab` said when a proposal with `reasons` was made: `owner` when they
    name a decision that experts of one lab settled, else `agent`, which is exact for every
    decision the value decides."""
    heads = tuple(
        f"decision {decision.id} "
        for decision in task.decisions
        if isinstance(decision, Taken) and experts.by_one_lab(decision)
    )
    return "owner" if any(line.startswith(heads) for line in reasons) else "agent"


def one_lab(record: Record, world: World | None) -> experts.OneLab:
    """`branch.one_lab` by the world's settings, else by the proposal on record (`said`)."""
    if world is not None:
        return world.rules.one_lab
    proposed = (record.landing or Landing()).proposed
    return said(record.task, proposed.reasons if proposed else ())
