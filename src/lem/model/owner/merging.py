"""Who the merge of an open pull request waits for
(`board_model.merge_wait` on `main`): only the owner's is a row of what waits for him.

`reads`: the merge agent, while no settled read covers the proposed tip, and after Lem refused a
merge because the base moved and no read of that tip answered it. `merges`: the board's server,
on a read whose verdict is `merge` for a request the merge agent may merge, while the owner's
merge stands, or while a merge call is queued on the forge. `relands`: the task's
session, once a read of the tip said that the moved base needs another round, while the
owner's merge stands on a moved base and the task holds the front of the merge line, or while
a read names a gap a builder closes, or that builder works, in a careful change the settings
let the merge agent merge, when nothing but its call makes the owner merge (`merge_gap.py`).
`front`: the task at the front of the merge line, while the owner's approval of this task
stands and waits behind it, with its base moved or a read that covers its tip
(`model/landing/merge_front.py`). `owner`: an open task with no proposal, a refusal by GitHub
or by Lem's rules, a read that calls him, and a read that came after Lem's refusal for the base
and gave no verdict. A merge intent with no outcome on record asks the owner to check GitHub. A
parked task waits for no new merge.
"""

from typing import TYPE_CHECKING, Literal

from msgspec.structs import replace

from lem.model.landing import (
    careful_words,
    merge,
    merge_careful,
    merge_front,
    merge_gap,
    merge_recheck,
    merge_standing,
    mergeread,
)
from lem.records.holds import Parked
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.owner.looks import Look
    from lem.records.landing.merge import Refused
    from lem.records.landing.propose import MergeRead

type Wait = Literal["owner", "reads", "merges", "relands", "front"]

OWNER: Wait = "owner"
MERGES: Wait = "merges"
RELANDS: Wait = "relands"
FRONT: Wait = "front"


def merge_wait(look: Look) -> Wait | None:
    """Who the merge waits for, if it is still pending."""
    record = look.record
    task = record.task
    landing = record.landing or Landing()
    proposed = landing.proposed
    if (
        task.status != "open"
        or isinstance(task.hold, Parked)
        or landing.phase in {"merged", "ended"}
    ):
        return None
    if proposed is None or landing.intent is not None:
        return OWNER
    if landing.accepted is not None or careful_words.after_proposal(record):
        return RELANDS if landing.accepted is None else MERGES
    refused = landing.refused
    if behind(look):
        return FRONT
    return (
        refused_wait(look, landing, refused)
        if refused is not None and refused.tip == proposed.tip
        else proposed_wait(look, landing)
    )


def behind(look: Look) -> bool:
    """Whether the owner's approval of this task waits in the merge line behind another
    task that holds its front, with nothing for its session to do meanwhile: its base moved,
    so its run waits for the front, or a read of the merge agent covers its tip. A tip that
    no read covers on the base as it is waits for the merge agent's read first."""
    holder = look.basis.front
    record = look.record
    if holder in {None, record.task.slug} or not merge_front.waits(record):
        return False
    landing = record.landing or Landing()
    base = look.basis.base
    moved = bool(base and merge_recheck.moved(landing, base))
    return moved or mergeread.latest(landing, look.basis.tree) is not None


def proposed_wait(look: Look, landing: Landing) -> Wait:
    """Who waits on a proposal no merge was refused for: a new round (one a read asked, or
    the owner's merge that stands on a moved base), the owner's merge that stands, the newest
    read of the tip, or the gap it names."""
    base = look.basis.base
    restands = bool(
        base
        and merge_recheck.moved(landing, base)
        and merge_standing.standing_of(look.record) is not None
    )
    if restands or mergeread.another_round(landing) is not None:
        return RELANDS
    read = mergeread.latest(landing, look.basis.tree)
    if read is None:
        return "reads"
    if merge_standing.standing_of(look.record) is not None:
        return MERGES
    if read.verdict == "merge" and owner_reason(look) is None:
        return MERGES
    return RELANDS if gap_of_session(look) else OWNER


def refused_wait(look: Look, landing: Landing, refused: Refused) -> Wait:
    """Who waits after a refused merge of the proposed tip: Lem's refusal for a moved base is
    the merge agent's to read, or a new round's; any other refusal is the owner's."""
    if refused.source != "lem" or refused.kind != "base":
        return OWNER
    base = look.basis.base
    if landing.standing is not None and base:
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
    """Whether a read calls the owner with no verdict after a refusal for a moved base."""
    if refused.source != "lem" or refused.kind != "base":
        return False
    read = mergeread.latest(landing, base_tree)
    if read is None or read.verdict is not None:
        return False
    if read_after_refusal is not None:
        return read_after_refusal
    return read.at > refused.at


def calling(look: Look) -> MergeRead | None:
    """The settled review, if any, of a merge that waits for the owner; none while the gap it
    names is the task's session's: due for a builder, or while its builder works."""
    landing = look.record.landing or Landing()
    read = mergeread.latest(landing, look.basis.tree)
    if landing.intent is not None or read is None:
        return None
    if read.verdict != "merge":
        return None if gap_of_session(look) else read
    why = owner_reason(look)
    return None if why is None else replace(read, why=why)


def owner_reason(look: Look) -> str | None:
    """Why the landing rules assign the merge to the owner."""
    basis = look.basis
    known = merge_careful.Known(
        land=basis.land, careful=basis.careful, feature=basis.feature
    )
    return merge.authority(look.record, verdict=False, known=known)


def gap_of_session(look: Look) -> bool:
    """Whether the newest read names a gap a builder closes, which is the task's session's and
    not the owner's: in a careful change the settings let the merge agent merge, no gap round
    yet, or the round's builder still works on the read's tip, and nothing but the call makes
    him merge."""
    landing = look.record.landing or Landing()
    read = mergeread.latest(landing, look.basis.tree)
    setting = merge_careful.setting(landing, None, look.basis.careful)
    owned = merge_gap.session_step(look.record, read, setting) is not None
    return owned and owner_reason(look) is None
