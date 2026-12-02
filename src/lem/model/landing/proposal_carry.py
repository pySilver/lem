"""What the new proposal keeps of the merge read and the owner's word."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing import (
    careful_words,
    carry,
    green_owner,
    merge_approval,
    merge_approval_keys,
    merge_recheck,
    resolution,
    review,
)
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.landing.propose import MergeRead, Proposed, Standing
    from lem.records.record import Record


def repaired(record: Record, landing: Landing, world: World) -> bool:
    """A builder's repair after red checks needs an answered review of the repaired change."""
    if not merge_recheck.repair(landing):
        return False
    resolution, proposed = landing.resolution, landing.proposed
    if (
        resolution is not None
        and proposed is not None
        and resolution.before == proposed.tip
    ):
        return False
    return not review.unmet(record, review.newest(landing), world)


def carried_read(
    landing: Landing, world: World, proposed: Proposed, *, conflict: bool
) -> MergeRead | None:
    """The usable read over the resolution (`resolution.carries`) or the clean rebase."""
    if not conflict:
        return carry.read_carries(landing, world)
    return resolution.carries(landing, world, careful=careful(landing, proposed))


def careful(landing: Landing, proposed: Proposed) -> bool:
    """The last whole-change careful call, which a conflict carry reads (`land.tip_carry`)."""
    return proposed.careful or bool(careful_words.review_reason(landing))


def resolved(landing: Landing, world: World, proposed: Proposed) -> bool:
    """Apply the last whole-change careful call to conflict carry (`land.tip_carry`)."""
    return resolution.tip_carries(landing, world, careful=careful(landing, proposed))


def carries(record: Record, world: World, proposed: Proposed) -> bool:
    """Whether the tip proposed before carries onto the new proposal: over a resolution a
    review read, a clean rebase git showed (`carry.proposed_carries`), or a builder's repair
    after red checks that a review read (`repaired`)."""
    landing = record.landing or Landing()
    return (
        resolved(landing, world, proposed)
        or carry.proposed_carries(landing, world)
        or repaired(record, landing, world)
    )


def approval(record: Record, world: World, proposed: Proposed) -> Standing | None:
    """The owner's approval after the new proposal `proposed` (`merge_approval.moved`)."""
    landing = record.landing or Landing()
    return merge_approval.moved(
        landing, proposed, carried=carries(record, world, proposed)
    )


def judged(
    record: Record, world: World, proposed: Proposed
) -> tuple[Proposed, MergeRead | None]:
    """Compute both judgments before the new proposal replaces the old one."""
    landing = record.landing or Landing()
    resolved_carry = resolved(landing, world, proposed)
    read = carried_read(landing, world, proposed, conflict=resolved_carry)
    if green_owner.one_lab(landing.proposed) != green_owner.one_lab(proposed):
        read = None  # branch.one_lab changed: a fresh read judges who merges
    judgment = merge_approval.judged(
        landing,
        proposed,
        carried=carries(record, world, proposed),
        heard=merge_approval_keys.heard(record),
    )
    why = (
        "The merge review carries after the read of the resolution."
        if resolved_carry
        else "The merge review carries over the clean rebase."
    )
    return (
        replace(
            proposed,
            merge_review="carried" if read else None,
            merge_review_why=why if read else None,
            owner_merge=judgment,
        ),
        read,
    )
