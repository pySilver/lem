"""The one writer of the owner's standing approval of a merge (`Landing.standing`) and of the
judgment of it that a proposal keeps (`Proposed.owner_merge`) (`landing.md` D, "Standing
merge"; E, "Owner merge refused for the base"). No other module makes a `Standing` or an
`OwnerMerge`.

Three acts write it:

- the grant: his own word for the tip he saw, refused for a moved base, for the front of the
  merge line, or by GitHub for a head behind its base, stands with the reasons it was not green
  and the criteria he saw (`granted`). Which refusal keeps his word is the caller's
  (`merge_standing.kept`, `front_kept.kept`, `behind_kept.behind`);
- the carry: a new proposal judges it (`judged`): it stands while it was his merge of the tip
  proposed before, that tip carries onto the tip now and the reasons are the ones he saw; else
  it ended, with why (`merge_approval_why.py`). Then it moves to the new tip, or goes (`carried`);
- the clear: a landing that starts over ends it, and its proposal says why (`cleared`).

Whether it stands now is one rule, `stands`, which every reader calls: the approval holds to
the proposal on record, the criteria are the ones he approved, and each reason it is not green
now is one he approved, compared by key (`merge_approval_keys.py`); an approval with no keys
(granted by Lem 0.4.9 or before, or on a proposal of those) by the digest of the reasons' words,
as those releases judged it (`merge_texts.holds`). What the carry and the repair of a red run
read is his approval on record, whether or not it stands now (`given`).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing import merge_approval_keys, merge_approval_why, merge_texts
from lem.records.landing.propose import OwnerMerge, Standing
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.base import Moment
    from lem.records.landing.propose import Proposed
    from lem.records.record import Record


def stands(record: Record, world: World | None = None) -> merge_approval_keys.Answer:
    """Whether his approval of this task's merge stands now, for a reader with the look
    `world` at the repository or with none, and why not when it does not."""
    landing = record.landing or Landing()
    why = merge_approval_keys.held(landing) or merge_approval_keys.against(
        record, world
    )
    return merge_approval_keys.Answer(approval=landing.standing, why=why)


def given(landing: Landing) -> Standing | None:
    """His approval on record: given by his word, moved by each proposal that carried it, not
    cleared; whether it stands now is `stands`. The repair of a red run on a moved base and the
    strict base of his round read it."""
    return landing.standing


def granted(proposed: Proposed, via: str, now: Moment) -> Standing:
    """His approval of the proposed tip since `now`, by his act `via`, with the reasons and
    criteria of the proposal he saw: their digest, and the keys of the reasons beside it."""
    return Standing(
        tip=proposed.tip,
        reasons_digest=merge_texts.digest_of(proposed.reasons, proposed.contract),
        by_act=via,
        at=now,
        reason_keys=proposed.reason_keys,
    )


def judged(
    landing: Landing, digest: str, *, carried: bool, tip: str | None = None
) -> OwnerMerge | None:
    """The judgment of his approval by a new proposal at `tip` whose reasons and criteria have
    `digest`: it stands while it was his merge of the tip proposed before, that tip carries
    onto the tip now (`carried`: `proposed_carries`, or a resolution's carry) and the reasons
    it was not green are the same; else it ended, with why. None with no approval."""
    kept, proposed = landing.standing, landing.proposed
    if kept is None:
        return None
    if proposed is None or kept.tip != proposed.tip:
        return ended("the change is not the one the owner merged")
    if not carried:
        return ended(merge_approval_why.uncarried(landing, tip))
    if kept.reasons_digest != digest:
        return ended("the reasons it is not green changed")
    return OwnerMerge(state="stands", why="the change and its reasons stay")


def ended(why: str) -> OwnerMerge:
    """The judgment that his approval ended, and why."""
    return OwnerMerge(state="ended", why=why)


def carried(landing: Landing, made: Proposed) -> Landing:
    """The landing after the proposal `made`: his approval moved to its tip while the
    proposal's judgment says it stands, and gone when it ended; as it was with no approval or
    no judgment."""
    approval = made.owner_merge
    if landing.standing is None or approval is None:
        return landing
    stands = approval.state == "stands"
    kept = replace(landing.standing, tip=made.tip) if stands else None
    return replace(landing, standing=kept)


def cleared(landing: Landing, why: str) -> Landing:
    """The landing with his approval gone at a start over; when one stood, its proposal says
    that it ended, and why."""
    proposed = landing.proposed
    # only a standing merge of the owner ends: a proposal he never approved has none
    if proposed is not None and landing.standing is not None:
        proposed = replace(
            proposed, owner_merge=ended(f"the landing started over: {why}")
        )
    return replace(landing, standing=None, proposed=proposed)
