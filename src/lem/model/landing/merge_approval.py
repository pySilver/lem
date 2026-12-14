"""The one writer of the owner's standing approval of a merge (`Landing.standing`) and of the
judgment of it that a proposal keeps (`Proposed.owner_merge`) (`landing.md` D, "Standing
merge"; E, "Owner merge refused for the base"). No other module makes a `Standing` or an
`OwnerMerge`.

Three acts write it:

- the grant: his own word for the tip he saw, refused for a moved base, for the front of the
  merge line, or by GitHub for a head behind its base, stands with the reasons it was not green
  and the criteria he saw (`granted`). Which refusal keeps his word is the caller's
  (`merge_standing.kept`, `front_kept.kept`, `behind_kept.behind`);
- the carry: a new proposal judges it, and the proposal keeps the view of the rule (`judged`):
  it stands while it was his merge of the tip proposed before, that tip carries onto the tip
  now (a review's carry, a resolution's, or git's merge of that tip onto origin's base as it is
  now, which is the tip's tree: `carry.proposed_carries`), the criteria are the same and each
  reason is one he approved; else why not (`merge_approval_why.py`). It moves to the new tip
  while the change and the criteria carry, a new reason too, which holds it only while it is
  there; it goes when the change or the criteria are not his, when he answered the merge call
  of the tip proposed before with Repair after it, or, for an approval with no keys or keys of
  the first form, when the reasons' words changed (`moved`);
- the clear: a landing that starts over ends it, and its proposal says why (`cleared`).

When a proposal after a conflict's resolution ends it, the landing keeps the moment of his first
approval (`first_of`, `Landing.first_approval`), and his next approval ranks the task in the
merge line by that moment (`front_authority.of`; decision 28 of
`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`).

Whether it stands now is one rule, `stands`, which every reader calls: the approval holds to
the proposal on record, he did not say after it that he reviews this one (`Task.owner_review`),
the criteria are the ones he approved, each reason it is not green now is one he approved,
compared by key (`merge_approval_keys.py`), and, for an approval that his answer to the review's
stop granted, the merge agent's newest read of the proposed tip says merge and no earlier read
of it called him (`merge_approval_keys.merge_read`): before the first read, and after a call, it
does not stand, so the board's server merges it in his name only on a read that says merge, and
a call asks him (`docs/plans/2026-12-10-stop-merge-answer-merges-once.md`, task 2). While his
repair at the merge call of the proposed tip has not ended, no approval of that tip stands, and
after its end with no commit only an approval he gave after his repair stands
(`owner_repair.held`); an approval that does not stand for that reason moves to no new tip
(`judgment`). An approval
with no keys (granted by Lem 0.4.9 or before, or on a proposal of those) or with keys of the
first form, which hold no facts (Lem 0.4.10 to 0.4.12), is judged by the digest of the reasons'
words, as those releases judged it (`merge_texts.holds`). What the carry and the repair of a red
run read is his approval on record, whether or not it stands now (`merge_approval_given.py`).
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
    """His approval of the proposed tip since `now`, by his act (`act`: how he gave it, and the
    proof of his word), with the reasons and
    criteria of the proposal he saw: their digest, and the keys of the reasons beside it; and
    his word that he reviews the task as the record holds it now (`review_seen`, the task's
    `owner_review`), which each carry to a new tip keeps; for his stop answer, also the number
    of those words that it saw (`review_count`), which `merge_approval_keys.heard` reads in place
    of the moment. Each caller of Lem's keeps the digest of the task's criteria with it
    (`with_criteria`).

    The proof is his word that grants it, as Lem checked it, a required part of `act`, so that
    each caller passes the word it carries from the call (`merge_standing.kept`,
    `front_kept.kept`, `behind_kept.behind`) or from the record it continues
    (`stop_grant.granted`, his stop answer's); None only where that record is of a release
    before Lem kept his words."""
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
    """The view of the rule at the new proposal `made`, which the proposal keeps and its pull
    request shows: his approval stands while it was his merge of the tip proposed before, that
    tip carries onto the tip now (`carried`: `proposed_carries`, or a resolution's carry), the
    criteria are the same, each reason it is not green is one he approved, and no word of his
    that he reviews the task holds it (`heard`, `merge_approval_keys.heard` of the record, as
    `stands` reads it); else why not. None with no approval."""
    if landing.standing is None:
        return None
    why, _ = judgment(landing, made, carried=carried)
    why = why or heard
    if why is None:
        return OwnerMerge(state="stands", why="the change and its reasons stay")
    return ended(why)


def moved(landing: Landing, made: Proposed, *, carried: bool) -> Standing | None:
    """His approval after the new proposal `made`: moved to its tip while the change carried
    and the criteria are the same, also while a new reason holds it (it stands again when the
    reason goes); gone when the change or the criteria are not the ones he approved, when his
    repair at the merge call of the tip proposed before came after it (`owner_repair.held`),
    or, for an approval with no keys or keys of the first form, when the reasons' words
    changed. None with no approval."""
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
    """The moment of his first approval that a conflict's resolution ended, after a new
    proposal whose approval is `approval` (`moved` or a grant), read from the landing as the
    proposal left it (its `proposed` the new one, its `standing` the one before): when the
    proposal ends an approval in a round with a resolution (`Landing.resolution`, which each
    round's start clears), the moment that approval kept across every move, or an earlier one
    kept before; while his approval moves, is granted again or is still gone, the moment kept;
    None when it ends in a round with no resolution. His next approval ranks the task in the
    merge line by it (`front_authority.of`)."""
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
