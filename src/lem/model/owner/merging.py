"""Who an open merge waits for. Only `owner` gives the owner a row. Use `reads` until a settled
read counts for the proposed tip and fetched base (`kept_read.kept`). `merges` gives the server
a cleared, standing or queued merge. `front` waits behind another holder.

`relands` covers a new round, conflict, later careful word, moved-base recheck, short read of
changed output, gap or repair work. While his repair needs words, ask what to repair instead of
asking for a merge. A call or refusal that needs him stays his. With no outcome for an intent
ask him to check GitHub. A park asks for no new merge.
"""

from typing import TYPE_CHECKING, Literal

from lem.model.landing import (
    careful_words,
    conflict_kept,
    merge,
    merge_approval,
    merge_careful,
    merge_gap,
    merge_recheck,
    mergeread,
)
from lem.model.landing.front_authority import of as authority_of
from lem.model.landing.kept_read import counts
from lem.model.landing.owner_repair import running
from lem.model.landing.review_owed import seen as read_owed
from lem.model.owner import merge_behind
from lem.records.holds import Parked
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.owner.looks import Look
    from lem.records.landing.merge import Refused
    from lem.records.landing.propose import MergeRead
    from lem.records.landing.repair import OwnerRepair

type Wait = Literal["owner", "reads", "merges", "relands", "front"]

OWNER: Wait = "owner"
MERGES: Wait = "merges"
RELANDS: Wait = "relands"
FRONT: Wait = "front"


def merge_wait(look: Look) -> Wait | None:
    """Who the merge waits for, if it is still pending."""
    record = look.record
    landing = record.landing or Landing()
    proposed = landing.proposed
    if not pending(look):
        return None
    held = held_wait(look)
    if held is not None or proposed is None:
        return held or OWNER
    if landing.accepted is not None or careful_words.after_proposal(record):
        return RELANDS if landing.accepted is None else MERGES
    refused = landing.refused
    if merge_behind.behind(look, counted):
        return FRONT
    return (
        refused_wait(look, landing, refused)
        if refused is not None and refused.tip == proposed.tip
        else proposed_wait(look, landing)
    )


def pending(look: Look) -> bool:
    """Whether the merge of the task of `look` is still pending: an open task that is not
    parked, whose landing neither merged nor ended."""
    record = look.record
    task = record.task
    landing = record.landing or Landing()
    return (
        task.status == "open"
        and not isinstance(task.hold, Parked)
        and landing.phase not in {"merged", "ended"}
    )


def held_wait(look: Look) -> Wait | None:
    """Who a pending merge waits for before any read counts: the owner, with no proposal or
    with a merge call on record, which asks him to check GitHub; while his repair at the merge
    call of the proposed tip has not ended (`repairing`), the owner for his words of what to
    repair, else the task's session, whose builder makes it. None otherwise."""
    landing = look.record.landing or Landing()
    if landing.proposed is None or landing.intent is not None:
        return OWNER
    repair = repairing(look)
    if repair is None:
        return None
    return OWNER if repair.what is None else RELANDS


def repairing(look: Look) -> OwnerRepair | None:
    """An unfinished repair on the proposed tip with no merge call pending. Ask the owner for
    missing words, else let the session wait for its builder or end the repair. None on an end
    with no commit since the merge is his again.
    """
    landing = look.record.landing or Landing()
    if not pending(look) or landing.intent is not None or landing.accepted is not None:
        return None
    return running(landing)


def proposed_wait(look: Look, landing: Landing) -> Wait:
    """Who waits on a proposal no merge was refused for: a new round (one a read asked, the
    owner's merge that stands on a moved base, or the short read of changed output that its
    own commits owe, `review_owed.seen`), the owner's merge that stands, the newest read of
    the tip, or the gap it names."""
    base = look.basis.base
    stands = merge_approval.stands(look.record).standing is not None
    lined = authority_of(look.record, look.basis.land) is not None
    restands = bool(base and merge_recheck.moved(landing, base) and lined)
    if (
        restands
        or mergeread.another_round(landing) is not None
        or read_owed(look.record)
    ):
        return RELANDS
    read = counted(look)
    if read is None or mergeread.criteria_changed(look.record, read):
        return "reads"
    if stands:
        return MERGES
    if read.verdict == "merge" and owner_reason(look) is None:
        return MERGES
    return RELANDS if gap_of_session(look) else OWNER


def refused_wait(look: Look, landing: Landing, refused: Refused) -> Wait:
    """Who waits after a refused merge of the proposed tip: GitHub's refusal of the merge
    agent's merge for a conflict is a new round's onto the base; Lem's refusal for a moved base
    is the merge agent's to read, or a new round's; any other refusal is the owner's."""
    if refused.source != "lem" or refused.kind != "base":
        return RELANDS if conflict_kept.conflicting(refused) else OWNER
    base = look.basis.base
    if authority_of(look.record, look.basis.land) is not None and base:
        return (
            RELANDS
            if merge_recheck.moved(landing, base)
            else proposed_wait(look, landing)
        )
    if mergeread.another_round(landing) is not None:
        return RELANDS
    if calls_after_base_refusal(
        landing,
        refused,
        base_tree=look.basis.tree,
        read_after_refusal=look.read_after_refusal,
    ):
        return OWNER
    return "reads"


def calls_after_base_refusal(
    landing: Landing,
    refused: Refused,
    *,
    base_tree: str | None = None,
    read_after_refusal: bool | None,
) -> bool:
    """Whether a read calls the owner with no verdict after a refusal for a moved base: the
    read that counts on `base_tree`. A read with no verdict is kept whatever the owner's
    reasons, so none are asked."""
    if refused.source != "lem" or refused.kind != "base":
        return False
    read = counts(landing, base_tree, owners=False)
    if read is None or read.verdict is not None:
        return False
    if read_after_refusal is not None:
        return read_after_refusal
    return read.at > refused.at


def owner_reason(look: Look) -> str | None:
    """Why the landing rules assign the merge to the owner: the rule with no verdict, else the
    gap round that holds the read of origin's base as last fetched (`merge_gap.held`)."""
    basis = look.basis
    known = merge_careful.Known(
        land=basis.land, own_land=basis.own_land, feature=basis.feature
    )
    why = merge.authority(look.record, verdict=False, known=known)
    if why is not None:
        return why
    landing = look.record.landing or Landing()
    if merge_gap.held(landing, mergeread.latest(landing, basis.tree)):
        return merge_gap.HELD
    return None


def gap_of_session(look: Look) -> bool:
    """Whether the read that counts names a gap a builder closes, which is the task's
    session's and not the owner's: in a careful change, no gap round yet, or the round's
    builder still works on the read's tip, and nothing but the call makes him merge. Never
    while his approval stands: `merge.due` asks it before the gap, so his word beside a gap is
    his merge, or its recheck on a moved base."""
    if merge_approval.stands(look.record).standing is not None:
        return False
    owned = merge_gap.session_step(look.record, counted(look)) is not None
    return owned and owner_reason(look) is None


def counted(look: Look) -> MergeRead | None:
    """The read that counts for the proposed tip on origin's base as last fetched
    (`kept_read.counts`): the read that covers it, else the read kept there, with the reasons
    the landing rules give the merge to the owner (`owner_reason`)."""
    landing = look.record.landing or Landing()
    owners = owner_reason(look) is not None
    return counts(landing, look.basis.tree, owners=owners)
