"""The owner's standing approval and the proposal's judgment of it; no other module makes a
`Standing` or an `OwnerMerge`. His word holds over a moved base, another task at the front or a
head GitHub refused as behind; a start over clears it, and a conflict can end it but keep his
place (`first_of`).

`stands` checks the proposal, the criteria, the reasons and a later word that he reviews it,
comparing reasons by key, and by a digest of the text for an old key with no facts
(`merge_texts.holds`). A stop's answer needs a merge read with no earlier call on the tip. His
repair holds the tip and ends any earlier grant (`owner_repair.held`).

A new reason holds the approval only until it goes. A carry and a red run's repair need the
approval on record even while it cannot stand (`merge_approval_given.py`).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing import (
    green_proof,
    merge_approval_keys,
    merge_approval_why,
    merge_texts,
    owner_repair,
)
from lem.records.landing.propose import OwnerMerge, Standing
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.base import Moment
    from lem.records.landing.propose import Proposed
    from lem.records.owner_word import OwnerWord
    from lem.records.record import Record
    from lem.records.task import Task


def stands(record: Record, world: World | None = None) -> merge_approval_keys.Answer:
    """Whether his approval of this task's merge stands now, for a reader with the look
    `world` at the repository or with none, and why not when it does not."""
    landing = record.landing or Landing()
    held = merge_approval_keys.held(landing) or owner_repair.held(landing)
    why = (
        held
        or merge_approval_keys.heard(record)
        or merge_approval_keys.against(record, world)
        or merge_approval_keys.merge_read(record)
    )
    return merge_approval_keys.Answer(approval=landing.standing, why=why)


def granted(
    proposed: Proposed,
    act: tuple[str, OwnerWord | None],
    now: Moment,
    *,
    review_seen: Moment | None,
    review_count: int | None = None,
) -> Standing:
    """Grant his approval from `now` for the tip, reasons and criteria he saw. Keep his review mark
    so a later word can hold it. Take the proof from his call or the record it continues, which
    can predate proof.
    """
    via, proof = act
    return Standing(
        tip=proposed.tip,
        reasons_digest=merge_texts.digest_of(proposed.reasons, proposed.contract),
        by_act=via,
        at=now,
        reason_keys=proposed.reason_keys,
        review_seen=review_seen,
        review_count=review_count,
        proof=proof,
    )


def with_criteria(standing: Standing, task: Task) -> Standing:
    """His approval `standing` with the digest of the task's criteria with their tests now
    (`green_proof.criteria_digest`), which each carry to a new tip keeps: the server's run of
    the front of the merge line is the server's only while it is the digest of now. An approval
    with none gives that run to the task's session."""
    return replace(standing, criteria_digest=green_proof.criteria_digest(task))


def judged(
    landing: Landing, made: Proposed, *, carried: bool, heard: str | None = None
) -> OwnerMerge | None:
    """What the proposal shows of his approval, None without one. Require the previous tip to carry
    with the same criteria, every reason approved and no later word that he reviews the task
    (`merge_approval_keys.heard`).
    """
    if landing.standing is None:
        return None
    why, _ = judgment(landing, made, carried=carried)
    why = why or heard
    if why is None:
        return OwnerMerge(state="stands", why="the change and its reasons stay")
    return ended(why)


def moved(landing: Landing, made: Proposed, *, carried: bool) -> Standing | None:
    """Move his approval with the change and criteria even while a new reason holds it, since that
    reason can go. End it for a later repair (`owner_repair.held`) or changed words where old
    keys need the text. None without approval.
    """
    kept = landing.standing
    if kept is None:
        return None
    _, moves = judgment(landing, made, carried=carried)
    return replace(kept, tip=made.tip) if moves else None


def judgment(
    landing: Landing, made: Proposed, *, carried: bool
) -> tuple[str | None, bool]:
    """Why his approval does not stand at the proposal `made` (None: it stands), and whether
    it moves to its tip: the change and the criteria, his repair at the merge call of the tip
    proposed before, which his approval from before that repair does not outlive
    (`owner_repair.held`), then the reasons, by key, or by the digest of their words for an
    approval with no keys or keys of the first form."""
    kept, proposed = landing.standing, landing.proposed
    changed = merge_approval_why.changed(
        landing, made.tip, carried=carried
    ) or owner_repair.held(landing)
    if changed is not None or kept is None or proposed is None:
        return changed, False
    if not merge_texts.current(kept.reason_keys) or not merge_texts.current(
        made.reason_keys
    ):
        same = merge_texts.seen(kept, made)
        return (None if same else "the reasons it is not green changed"), same
    if made.contract != proposed.contract:
        return merge_approval_keys.CRITERIA, False
    return merge_approval_keys.new(kept.reason_keys or (), made.reason_keys or ()), True


def first_of(landing: Landing, approval: Standing | None) -> Moment | None:
    """Keep the first approval time when a resolution ends it so the next grant regains its place
    (`front_authority.of`). Read the new proposal with the old standing approval. An end without
    a resolution clears the time.
    """
    kept, before = landing.first_approval, landing.standing
    if approval is not None or before is None:
        return kept
    resolution = landing.resolution
    if resolution is None or resolution.before == resolution.after:
        return None
    return before.at if kept is None else min(kept, before.at)


def ended(why: str) -> OwnerMerge:
    """The judgment that his approval ended, and why."""
    return OwnerMerge(state="ended", why=why)


def cleared(landing: Landing, why: str) -> Landing:
    """The landing with his approval gone at a start over, and with it the moment of his
    first approval that a resolution ended (`first_of`); when one stood, its proposal says
    that it ended, and why."""
    proposed = landing.proposed
    # only a standing merge of the owner ends: a proposal he never approved has none
    if proposed is not None and landing.standing is not None:
        proposed = replace(
            proposed, owner_merge=ended(f"the landing started over: {why}")
        )
    return replace(landing, standing=None, proposed=proposed, first_approval=None)
