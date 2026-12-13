"""When a run of the checks counts only on origin's base as it is now (`base.holds` and
`checks.holds` in `preparing`).

A passed run counts on a base that moved with no conflict, so a merge of another task during a
run starts no rebase and no run by itself. Three rounds keep the strict rule: one the owner's
approval that stands started, whose run is on the new base before his merge, while no red
recheck's refusal waits for its fix (`merge_recheck.repair`); one the merge agent's read of
the proposed tip asked for, which only a run on the new base answers; and one GitHub's call of
a conflict started (`Started.conflicting`), whose tip goes onto the base GitHub merges onto, so
that GitHub's merge cannot conflict with it again. A pull request that GitHub shows behind its
base, which a rule of the base branch does not let merge, goes onto the new base too, whatever
run covers its tip (`behind`). A round of a task whose proposed tip the merge agent's newest
read cleared for merge keeps the strict rule as one the owner's approval started does: that
read holds the front of the merge line too, and its run is on the new base before its merge. A
tip that `base` put on the new base and that holds it is the same change as the proposal of that
tip on the base its checks ran on.
"""

from typing import TYPE_CHECKING

from lem.model.landing import (
    conflict_kept,
    merge_approval_given,
    merge_recheck,
    mergeread,
)
from lem.model.landing.world import Due

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.landing.record import Landing

CONFLICTING = (
    "GitHub called the pull request conflicting, and its run is on origin's base as it is "
    "now"
)
BEHIND = (
    "GitHub shows the pull request behind origin's base, which a rule of the base branch "
    "does not let merge"
)


def strict(landing: Landing) -> str | None:
    """Why a run counts only on origin's base as it is now; None when a run on the base it
    ran on counts."""
    approved = merge_approval_given.given(landing) is not None
    if approved and not merge_recheck.repair(landing):
        return (
            "the owner's approval stands, and its run is on origin's base as it is now"
        )
    read = mergeread.latest(landing)
    if (
        read is not None
        and read.verdict == "merge"
        and not merge_recheck.repair(landing)
    ):
        return (
            "the merge agent's read of the proposed tip says merge, and its run is on "
            "origin's base as it is now"
        )
    if mergeread.another_round(landing) is not None:
        return (
            "the merge agent's read asked another round on origin's base as it is now"
        )
    started = landing.started
    if started is not None and started.conflicting:
        return CONFLICTING
    return None


def put_on(landing: Landing, world: World) -> bool:
    """Whether `base` put the tip now on origin's base as it is now, and the tip holds it, so
    that the tip merges as itself (`carry.proposed_carries`): a base that moved, or went back
    under the tip, after the last move of `base` is not one it put the tip on."""
    based = landing.based
    return (
        world.base_in_tip
        and based is not None
        and (based.tip, based.base) == (world.tip, world.base)
    )


def behind(world: World) -> str | None:
    """Why GitHub's state of the open pull request takes the branch onto origin's base as it
    is now: GitHub shows its head behind the base, which a rule of the base branch does not let
    merge (`gh pr view --json mergeStateStatus` gives `BEHIND`), and the tip does not hold
    origin's base. None otherwise: a tip that holds it is on it, and its push comes with the
    proposal."""
    pull = world.pull
    if pull is None or pull.state != "open" or not pull.behind or world.base_in_tip:
        return None
    return BEHIND


def round_due(world: World) -> Due | None:
    """The new round of an open pull request that GitHub shows behind its base, before any
    merge is tried (`phases.pending`); None otherwise."""
    why = behind(world)
    return None if why is None else Due(step="start", why=f"{why}: a new round")


def conflict_due(landing: Landing) -> Due | None:
    """The new round onto the base of an open pull request after GitHub refused the merge
    agent's merge of its proposed tip for a conflict, with GitHub's line in its why, before any
    merge is tried (`phases.pending`, `conflict_kept.py`); None otherwise."""
    refused = conflict_kept.kept(landing)
    if refused is None:
        return None
    why = f"GitHub refused the merge of this tip: {refused.line}"
    return Due(step="start", why=f"{why}: a new round onto the base")
