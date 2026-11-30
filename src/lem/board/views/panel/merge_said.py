"""Why the merge's confirm step has nothing to do now (`board_task.merge_step` and
`board_model.stands_said` on `main`): the owner's merge stands (behind the front of the merge
line, too), the task is not open, Lem lands it again on the moved base, or the forge calls it
conflicting."""

from typing import TYPE_CHECKING

from lem.board import merge_look
from lem.board.views import merge_state, offers
from lem.board.views.where import recovery
from lem.model.landing import merge_standing
from lem.model.owner import merge_behind, merging

if TYPE_CHECKING:
    from lem.board.views.standing import Standing
    from lem.board.views.world import Seen, World
    from lem.model.owner.looks import Look
    from lem.records.record import Record

READS = (
    "Your merge stands. It goes through when the merge agent’s read of the new base says "
    "safe."
)
MERGES = "Your merge stands. Lem merges it now."
RELANDS = (
    "Lem lands it again: the base moved after the checks ran, so a merge now is refused "
    "the same way. The task’s session lands it again, and its new proposal is open for a "
    "merge."
)
GAP = (
    "A builder closes the gap the merge agent named: the task’s session lands it again, "
    "and a fresh merge agent reads the new tip."
)
CONFLICT = (
    "The forge calls its pull request conflicting with the base: Lem brings it onto the "
    "base first, and then it waits for you again."
)


def why_not(world: World, seen: Seen, standing: Standing) -> str | None:
    """Why there is nothing to merge now, or None while the board offers the merge."""
    record = seen.record
    pending = (
        recovery(record)
        or merge_state.said(record)
        or merge_look.parked_reason(record)
        or merge_state.proposal_fix(seen)
    )
    if pending is not None:
        return pending
    conflict = record.task.slug in world.forge.conflicts
    stands = merge_standing.standing_of(record)
    if stands is not None and not conflict:
        return stands_said(seen)
    if offers.merge_offered(seen, conflicts=world.forge.conflicts):
        return None
    if record.task.status != "open":
        label = standing.label.lower()
        return f"Nothing to merge now: the task is {label}."
    return held(seen.merge_look())


def held(look: Look) -> str:
    """What holds the merge of an open task: a builder for the gap the merge agent named, a
    new round on the moved base, or a conflict."""
    if merging.gap_of_session(look):
        return GAP
    return RELANDS if merging.merge_wait(look) == "relands" else CONFLICT


def stands_said(seen: Seen) -> str:
    """Where the owner's merge that stands goes: behind the front of the merge line, through
    a read of the new base, or to the server's merge now."""
    look = seen.merge_look()
    holder = look.basis.front
    if merge_behind.behind(look):
        return (
            f"Your merge stands. It waits behind {holder}, whose run holds the front of the "
            "merge line, and Lem lands it after that task."
        )
    return READS if refused_for_base(seen.record) else MERGES


def refused_for_base(record: Record) -> bool:
    """Whether Lem refused the owner's merge of the proposed tip because the base moved."""
    landing = record.landing
    refused = landing.refused if landing else None
    proposed = landing.proposed if landing else None
    if refused is None or proposed is None:
        return False
    lems = refused.source == "lem" and refused.kind == "base"
    return lems and refused.by == "owner" and refused.tip == proposed.tip
