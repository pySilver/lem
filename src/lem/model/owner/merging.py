"""Who the merge of an open pull request waits for
(`board_model.merge_wait` on `main`): only the owner's is a row of what waits for him.

`reads`: the merge agent, while no settled read counts for the proposed tip on origin's base as
last fetched (`counted`: none covers it, and none is kept there because the merge is the owner's
or its gap the session's, `kept_read.kept`), and after Lem refused a merge because the base
moved and no read of that tip answered it. `merges`: the board's server, on a read whose verdict
is `merge` for a request the merge agent may merge, while the owner's merge stands, or while a
merge call is queued on the forge. `relands`: the task's session, once the owner's careful word
came after a proposal made without it and no merge call is queued on the forge, after GitHub
refused the merge agent's merge of the tip for a conflict (`model/landing/conflict_kept.py`),
once a read of the tip said that the moved base needs another round, while the owner's merge
stands on a moved base, or the merge agent's read that says merge holds the task's place in the
merge line on a moved base (`front_authority.py`), or while a read names a
gap a builder closes, or that builder works, in a careful change, when nothing but its call
makes the owner merge (`merge_gap.py`), or while the builder of the owner's repair at the merge
call of the proposed tip works on it, or waits for its end (`model/landing/owner_repair.py`;
`docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md`, task 3).
`front`: the task at the front of the merge line, while the authority of this task (the
owner's approval that stands, or the merge agent's read that says merge) waits behind it, with
its base moved or a read that counts for its tip (`model/landing/merge_front.py`,
`merge_behind.py`). `owner`: an open task with no proposal,
any other refusal by GitHub, a refusal by Lem's rules, a read that calls him, and a read that
came after Lem's refusal for the base and gave no verdict, and his repair at the merge call of the
proposed tip while it waits for his words of what to repair (`repairing`): the question of what
to repair is then his wait in place of his merge. A merge intent with no outcome on record asks
the owner to check GitHub. A parked task waits for no new merge.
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
    """The owner's repair at the merge call of the proposed tip while it has not ended, on a
    pull request whose merge is pending with no merge call on record
    (`owner_repair.running`): the question of what to repair waits for his answer while it has
    no words of his, which is his wait in place of his merge; else its builder works, or the
    session ends it, which is the task's session's, as the gap's builder is. None otherwise,
    also once it ended with no commit, when the merge of the tip is his again."""
    landing = look.record.landing or Landing()
    if not pending(look) or landing.intent is not None or landing.accepted is not None:
        return None
    return running(landing)


def proposed_wait(look: Look, landing: Landing) -> Wait:
    """Who waits on a proposal no merge was refused for: a new round (one a read asked, or
    the owner's merge that stands on a moved base), the owner's merge that stands, the newest
    read of the tip, or the gap it names."""
    base = look.basis.base
    stands = merge_approval.stands(look.record).standing is not None
    lined = authority_of(look.record, look.basis.land) is not None
    restands = bool(base and merge_recheck.moved(landing, base) and lined)
    if restands or mergeread.another_round(landing) is not None:
        return RELANDS
    read = counted(look)
    if read is None:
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
