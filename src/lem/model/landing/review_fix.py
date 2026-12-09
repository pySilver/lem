"""The repair the owner asked for, due again until the reviewed change moves."""

from typing import TYPE_CHECKING

from lem.model.landing import review_cover, review_run
from lem.model.landing.world import Due, Held

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.landing.record import Landing
    from lem.records.landing.review import Reviewed
    from lem.records.record import Record

STEP = "review-fix"


def unchanged(landing: Landing, world: World, review: Reviewed) -> bool:
    """Whether the tip still represents the reviewed change, including an empty commit."""
    if world.repair_same:
        return True
    checked = landing.checked
    return review_cover.covers(review, landing, world) or (
        checked is not None and checked.tip == review.tip and world.tree == checked.tree
    )


def holds(record: Record, world: World) -> Held | Due:
    """Require the repair before the next review can read the same change."""
    landing = record.landing
    found = review_run.repairing(landing) if landing else None
    if landing is None or found is None:
        return Held(why="no repair of a stopped review is due")
    answer, review = found
    if unchanged(landing, world, review):
        return Due(
            step=STEP,
            why=f"the owner asked for the fix of review round {answer.round} before another review",
        )
    return Held(why="the branch changed after the stopped review")
