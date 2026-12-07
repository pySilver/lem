"""What the new proposal keeps of the merge read and the owner's word.

`onto` is the one fact of the proposal that only `propose` asks git
(`app/landing/propose_onto.py`): whether git's merge of the tip the owner approved, proposed
before, onto origin's base as it is now is the tree of the tip now (`carry.proposed_carries`).
It carries his approval over a clean rebase that no review's carry reaches, and the merge
agent's read with it only while his approval still stands after the new proposal: where the
same proposal ends it (a change of the criteria, a new reason), the merge is the merge agent's,
and its read carries by the review's proofs alone.
"""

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
from lem.model.landing.stop_grant import granted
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
    landing: Landing, world: World, proposed: Proposed, *, conflict: bool, onto: bool
) -> MergeRead | None:
    """The usable read over the resolution (`resolution.carries`) or the clean rebase, `onto`
    among its proofs (`carry.read_carries`)."""
    if not conflict:
        return carry.read_carries(landing, world, onto=onto)
    return resolution.carries(landing, world, careful=careful(landing, proposed))


def careful(landing: Landing, proposed: Proposed) -> bool:
    """The last whole-change careful call, which a conflict carry reads (`land.tip_carry`)."""
    return proposed.careful or bool(careful_words.review_reason(landing))


def resolved(landing: Landing, world: World, proposed: Proposed) -> bool:
    """Apply the last whole-change careful call to conflict carry (`land.tip_carry`)."""
    return resolution.tip_carries(landing, world, careful=careful(landing, proposed))


def carries(
    record: Record, world: World, proposed: Proposed, *, onto: bool = False
) -> bool:
    """Whether the tip proposed before carries onto the new proposal: over a resolution a
    review read, a clean rebase git showed (`carry.proposed_carries`, with `onto` for his
    approval of that tip), or a builder's repair after red checks that a review read
    (`repaired`)."""
    landing = record.landing or Landing()
    return (
        resolved(landing, world, proposed)
        or carry.proposed_carries(landing, world, onto=onto)
        or repaired(record, landing, world)
    )


def approval(
    record: Record, world: World, proposed: Proposed, *, onto: bool = False
) -> Standing | None:
    """The owner's approval after the new proposal `proposed`: the one his answer "merge with
    the findings filed" at the stop after review rounds that keep leaving a must-fix grants
    for the change he answered (`stop_grant.granted`), which replaces any earlier one; else
    his approval on record, moved or gone (`merge_approval.moved`)."""
    landing = record.landing or Landing()
    return granted(record, world, proposed) or merge_approval.moved(
        landing, proposed, carried=carries(record, world, proposed, onto=onto)
    )


def judged(
    record: Record, world: World, proposed: Proposed, *, onto: bool = False
) -> tuple[Proposed, MergeRead | None]:
    """Compute both judgments before the new proposal replaces the old one: his approval
    first, since the read carries by `onto` only while it still stands. A proposal whose
    approval his answer at the stop grants keeps no judgment of an earlier one."""
    landing = record.landing or Landing()
    resolved_carry = resolved(landing, world, proposed)
    judgment = merge_approval.judged(
        landing,
        proposed,
        carried=carries(record, world, proposed, onto=onto),
        heard=merge_approval_keys.heard(record),
    )
    read = carried_read(
        landing,
        world,
        proposed,
        conflict=resolved_carry,
        onto=onto and judgment is not None and judgment.state == "stands",
    )
    if green_owner.one_lab(landing.proposed) != green_owner.one_lab(proposed):
        read = None  # branch.one_lab changed: a fresh read judges who merges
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
            owner_merge=None if granted(record, world, proposed) else judgment,
        ),
        read,
    )
