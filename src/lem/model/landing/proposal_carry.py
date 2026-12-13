"""What the new proposal keeps of the merge read and the owner's word.

`onto` is the one fact of the proposal that only `propose` asks git
(`app/landing/propose_onto.py`): whether git's merge of the tip the owner approved, proposed
before, onto origin's base as it is now is the tree of the tip now (`carry.proposed_carries`).
It carries his approval over a clean rebase that no review's carry reaches, and the merge
agent's read with it, also a read that says merge with no approval of his, which holds the front
of the merge line (`carry.approved_tip`); a read beside his approval carries by it only while
his approval still stands after the new proposal: where the same proposal ends it (a change of
the criteria, a new reason), the merge is the merge agent's, and its read carries by the
review's proofs alone. After a stop of the server's run of the front that took the task out of
the line (a red run, a changed tree), a repair that a review covers carries his approval and
the merge agent's read that says merge to the repaired tip (`repaired`, `stop_read`).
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
from lem.model.landing.front_stop import out as stop_out
from lem.model.landing.repair_round import base_of
from lem.model.landing.stop_grant import granted
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.landing.propose import MergeRead, Proposed, Standing
    from lem.records.record import Record


def repaired(
    record: Record, landing: Landing, world: World, proposed: Proposed
) -> bool:
    """A builder's repair after red checks, or after a stop of the server's run of the front
    that took the task out of the line (`front_stop.out`: a red run, a changed tree, a
    conflict), needs an answered review of the repaired change. A resolution of a conflict in
    the round carries by `resolved` alone when it met the tip proposed before, and never for
    a careful request (`resolution.py`), also when it met a tip that a clean rebase of the
    same round made: careful as the new proposal `proposed` says, as `resolved` reads it, so
    that the owner's careful word during the repair counts."""
    if not merge_recheck.repair(landing) and stop_out(record) is None:
        return False
    resolution, before = landing.resolution, landing.proposed
    if (
        resolution is not None
        and before is not None
        and (resolution.before == before.tip or careful(landing, proposed))
    ):
        return False
    return not review.unmet(record, review.newest(landing), world)


def carried_read(
    record: Record, world: World, proposed: Proposed, *, conflict: bool, onto: bool
) -> MergeRead | None:
    """The usable read over the resolution (`resolution.carries`), the clean rebase, `onto`
    among its proofs (`carry.read_carries`), or a repair that a review covers after a stop of
    the server's run of the front (`stop_read`)."""
    landing = record.landing or Landing()
    if conflict:
        return resolution.carries(
            landing,
            world,
            careful=careful(landing, proposed),
            base=base_of(record, world),
        )
    carried = carry.read_carries(landing, world, onto=onto)
    return carried or stop_read(record, world, proposed)


def stop_read(record: Record, world: World, proposed: Proposed) -> MergeRead | None:
    """The merge agent's read that says merge, carried onto the repaired tip of the new
    proposal `proposed` after a stop of the server's run of the front took the task out of the
    line (`front_stop.out`) and a review covers the repair (`repaired`), so that the task comes
    back by the moment of its first read; None otherwise."""
    landing = record.landing or Landing()
    read = carry.latest(landing)
    if read is None or read.verdict != "merge":
        return None
    if stop_out(record) is None or not repaired(record, landing, world, proposed):
        return None
    return carry.moved(read, world, landing.reads)


def careful(landing: Landing, proposed: Proposed) -> bool:
    """The last whole-change careful call, which a conflict carry reads (`land.tip_carry`)."""
    return proposed.careful or bool(careful_words.review_reason(landing))


def resolved(record: Record, world: World, proposed: Proposed) -> bool:
    """Apply the last whole-change careful call to conflict carry (`land.tip_carry`), on the
    base the round judges a resolution on (`repair_round.base_of`)."""
    landing = record.landing or Landing()
    return resolution.tip_carries(
        landing,
        world,
        careful=careful(landing, proposed),
        base=base_of(record, world),
    )


def carries(
    record: Record, world: World, proposed: Proposed, *, onto: bool = False
) -> bool:
    """Whether the tip proposed before carries onto the new proposal: over a resolution a
    review read, a clean rebase git showed (`carry.proposed_carries`, with `onto` for his
    approval of that tip), or a builder's repair after red checks that a review read
    (`repaired`)."""
    landing = record.landing or Landing()
    return (
        resolved(record, world, proposed)
        or carry.proposed_carries(landing, world, onto=onto)
        or repaired(record, landing, world, proposed)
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
    resolved_carry = resolved(record, world, proposed)
    judgment = merge_approval.judged(
        landing,
        proposed,
        carried=carries(record, world, proposed, onto=onto),
        heard=merge_approval_keys.heard(record),
    )
    read = carried_read(
        record,
        world,
        proposed,
        conflict=resolved_carry,
        onto=onto and (judgment is None or judgment.state == "stands"),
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
