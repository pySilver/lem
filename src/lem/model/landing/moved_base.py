"""When a run of the checks counts only on origin's base as it is now (`base.holds` and
`checks.holds` in `preparing`).

A passed run counts on a base that moved with no conflict, so a merge of another task during a
run starts no rebase and no run by itself. Two rounds keep the strict rule: one the owner's
approval that stands started, whose run is on the new base before his merge, while no red
recheck's refusal waits for its fix (`merge_recheck.repair`); and one the merge agent's read of
the proposed tip asked for, which only a run on the new base answers. A tip that `base` put on
the new base and that holds it is the same change as the proposal of that tip on the base its
checks ran on.
"""

from typing import TYPE_CHECKING

from lem.model.landing import merge_recheck, mergeread

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.landing.record import Landing


def strict(landing: Landing) -> str | None:
    """Why a run counts only on origin's base as it is now; None when a run on the base it
    ran on counts."""
    if landing.standing is not None and not merge_recheck.repair(landing):
        return (
            "the owner's approval stands, and its run is on origin's base as it is now"
        )
    if mergeread.another_round(landing) is not None:
        return (
            "the merge agent's read asked another round on origin's base as it is now"
        )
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
