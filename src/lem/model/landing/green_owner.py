"""The reasons of green that the owner's absence gives (`main:land.not_green`): criteria
nobody approved or approved without him, and each decision of his taken by the dialectic, by
experts that did not settle it by `branch.one_lab`, left unsettled, or taken by time when he
did not answer a card in the release before (`model/owner/picked.py`).

`branch.one_lab` has one writer: `propose` takes it from the world and keeps it in the
proposal (`Proposed.one_lab`). Every later read of that proposal, with a world or with none,
takes the proposal's value, so the board, the owner list, the merge agent's facts and a
standing merge's digest agree until the next proposal; with no proposal, and for one of Lem
0.4.8 or before, which names none, it reads as `owner`."""

from typing import TYPE_CHECKING

from lem.model.landing import green_reason, green_words
from lem.model.owner import picked
from lem.records.decisions import Taken

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.model.decisions.experts import OneLab
    from lem.model.landing.world import World
    from lem.records.landing.propose import Proposed
    from lem.records.landing.record import Landing
    from lem.records.task import Task

UNSETTLED = "the lead's pick, which no level of the ladder settled"
ALONE = "while the task ran without the owner"
ONE_FAMILY = ", which no two model families settled"


def approval(task: Task) -> tuple[green_reason.Reason, ...]:
    """The reason of the approval: none, or the newest made without him, which only a task
    that ran without him makes: a night's, one the key `--auto` opened, or one that went alone
    by his "go alone" or "busy" of Lem 0.4.26, whatever its mode now."""
    approvals = task.criteria.approvals
    if not approvals:
        return (green_reason.made("unapproved", "nobody approved the criteria"),)
    newest = approvals[-1]
    if newest.by != "alone":
        return ()
    how = ALONE
    day = newest.at.date().isoformat()
    return (
        green_reason.made(
            "approved-alone",
            f"the owner did not approve the criteria: they were approved on {day} {how}",
            str(newest.number),
            facts=(how,),
        ),
    )


def decided(decision: Taken, who: Callable[[Taken], str] = green_words.taken_by) -> str:
    """A decision of his taken without him, as a reason, its taker as `who` names it: in the
    digest's words by default. A pick by time names how long its card waited and its event's
    document."""
    how = UNSETTLED if decision.unsettled else f"by {who(decision)}"
    if decision.by == "experts":
        how += ONE_FAMILY
    if decision.waited is not None:
        how = (
            f"by Lem after its card waited {picked.minutes(decision.waited)} with no answer; the "
            f"owner reads {picked.document(decision)} and rules"
        )
    what = f'({decision.what}): "{decision.chose}"'
    return f"decision {decision.id} was taken without the owner {what}, {how}"


def decisions(task: Task, one_lab: OneLab) -> tuple[green_reason.Reason, ...]:
    """Each decision of his taken by the dialectic, by experts that did not settle it by
    `one_lab`, left unsettled, or taken by time."""
    return tuple(
        green_reason.made("decision", decided(decision), str(decision.id))
        for decision in task.decisions
        if isinstance(decision, Taken) and green_words.without_him(decision, one_lab)
    )


def one_lab(proposed: Proposed | None) -> OneLab:
    """The `branch.one_lab` a proposal took; `owner` with no proposal, and for one of Lem 0.4.8
    or before, which names none."""
    taken = proposed.one_lab if proposed else None
    return taken or "owner"


def proven_link(landing: Landing, world: World | None) -> bool:
    """A view can show saved proof. A live decision needs fresh proof of the same base."""
    proposal = landing.proposed
    if world is None:
        return bool(proposal and proposal.link_case)
    checked = landing.checked
    if not world.link_case or not checked:
        return False
    return checked.base == world.base and checked.tip == world.tip
