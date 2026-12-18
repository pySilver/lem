"""The merge agent's read carried over a conflict with the base (`landing.md` D, "Merge read
carry, conflict"; `stages/conflict.md`): the read before had a real verdict, and the one read
of the builder's resolution found nothing, was answered and called nothing careful, with no
commit after the resolution, on the base it was made on, and no must-fix left by the review
before it. A careful request never carries over a resolved conflict."""

from typing import TYPE_CHECKING

from lem.model.landing import carry

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.base import Sha
    from lem.records.landing.propose import MergeRead
    from lem.records.landing.record import Landing
    from lem.records.landing.review import Reviewed


def read_of(landing: Landing) -> Reviewed | None:
    """The review that read the resolution, when one did."""
    resolution = landing.resolution
    if resolution is None or resolution.read is None:
        return None
    found = (
        review
        for review in landing.reviews
        if review.attempt == resolution.read and review.of == "resolution"
    )
    return next(found, None)


def clean(review: Reviewed | None) -> bool:
    """Whether the answered review found no defect in the resolution and called nothing careful."""
    return (
        review is not None
        and bool(review.answered)
        and not any(
            (
                review.counts.must_fix,
                review.counts.should,
                review.counts.nit,
            )
        )
        and review.careful is False
    )


def tip_carries(
    landing: Landing, world: World, *, careful: bool, base: Sha | None = None
) -> bool:
    """Carry through a resolution of the proposed tip only outside a careful request. Require the
    right base (`repair_round.base_of`), only filed items after, a clean resolution read and
    coverage before it without a must-fix (`carry.covers_before`).
    """
    resolution, proposed = landing.resolution, landing.proposed
    if careful or resolution is None or proposed is None:
        return False
    if resolution.before != proposed.tip or resolution.base != (base or world.base):
        return False
    if resolution.after != world.tip and not world.items_from(resolution.after):
        return False
    read, prior = read_of(landing), carry.newest(landing)
    last = landing.reviews[-1:]
    if read is None or prior is None or (read,) != last:
        return False
    return (
        read.tip == resolution.after
        and clean(read)
        and carry.covers_before(landing, resolution.before)
        and not prior.counts.must_fix
    )


def carries(
    landing: Landing, world: World, *, careful: bool, base: Sha | None = None
) -> MergeRead | None:
    """The merge agent's read of the tip proposed before, carried onto the resolved tip, or
    None; `base` as `tip_carries` reads it."""
    read = carry.latest(landing)
    if read is None or not tip_carries(landing, world, careful=careful, base=base):
        return None
    return carry.moved(read, world, landing.reads)
