"""When a run of the checks counts only on origin's base as it is now (`base.holds` and
`checks.holds` in `preparing`).

A passed run counts on a base that moved with no conflict, so a merge of another task during a
run starts no rebase and no run by itself. These rounds keep the strict rule: one of a task
whose authority holds its place in the merge line (the owner's approval on record, or the merge
agent's read of the proposed tip that says merge for a request it may merge,
`front_authority.cleared`), whose run is on the new base before its merge; one the merge
agent's read asked for, which only a run on the new base answers; and one GitHub's call of a
conflict started (`Started.conflicting`), whose tip goes onto the base GitHub merges onto, so
that GitHub's merge cannot conflict with it again. A pull request that GitHub shows behind its
base, which a rule of the base branch does not let merge, goes onto the new base too, whatever
run covers its tip (`behind`).

The round of a repair after the front's run stopped (`repair_round.py`: a red recheck's
refusal, or a stop line that took the task out of the front) is strict once: its `base` takes
origin's base as it is then before its checks, and after that one look it takes no move of the
base while a passed run covers its tip, which `base.moved` reads (`repair_round.taken`), until
the front's run.
"""

from typing import TYPE_CHECKING

from lem.model.landing import (
    conflict_kept,
    front_authority,
    merge_approval_given,
    mergeread,
    repair_round,
)
from lem.model.landing.world import Due
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.record import Record

CONFLICTING = (
    "GitHub called the pull request conflicting, and its run is on origin's base as it is "
    "now"
)
BEHIND = (
    "GitHub shows the pull request behind origin's base, which a rule of the base branch "
    "does not let merge"
)


APPROVED = "the owner's approval stands, and its run is on origin's base as it is now"
CLEARED = (
    "the merge agent's read of the proposed tip says merge, and its run is on origin's base "
    "as it is now"
)
ANOTHER = "the merge agent's read asked another round on origin's base as it is now"
REPAIR = (
    "the repair of the round takes origin's base as it is now once before its next run of "
    "the checks"
)


def strict(record: Record, land: front_authority.Land) -> str | None:
    """Why a run counts only on origin's base as it is now; None when a run on the base it
    ran on counts. `land` is `branch.land` as the settings give it, by which the merge agent's
    read holds the front (`front_authority.cleared`). His approval counts as it is on record
    (`merge_approval_given.given`), not as it stands now: a reason that holds it while his
    round runs keeps its run on the new base, as the merge reads it (`merge_recheck.refusal`).
    A repair's round is strict until its one look at the newest base (`repair_round.taken`)."""
    landing = record.landing or Landing()
    if repair_round.began(record) is not None:
        return None if repair_round.taken(record) else REPAIR
    started = landing.started
    found = (
        (merge_approval_given.given(landing) is not None, APPROVED),
        (front_authority.cleared(record, land) is not None, CLEARED),
        (mergeread.another_round(landing) is not None, ANOTHER),
        (started is not None and started.conflicting, CONFLICTING),
    )
    return next((pair[1] for pair in found if pair[0]), None)


def behind(world: World) -> str | None:
    """Why GitHub's state of the open pull request takes the branch onto origin's base as it
    is now: GitHub shows its head behind the base, which a rule of the base branch does not let
    merge (`gh pr view --json mergeStateStatus` gives `BEHIND`), and the tip does not hold
    origin's base. None otherwise: a tip that holds it is on it, and its push comes with the
    proposal."""
    pull = world.pull
    if pull is None or pull.state != "open" or not pull.behind or world.base_in_tip:
        return None
    return BEHIND


def round_due(world: World) -> Due | None:
    """The new round of an open pull request that GitHub shows behind its base, before any
    merge is tried (`phases.pending`); None otherwise."""
    why = behind(world)
    return None if why is None else Due(step="start", why=f"{why}: a new round")


def conflict_due(landing: Landing) -> Due | None:
    """The new round onto the base of an open pull request after GitHub refused the merge
    agent's merge of its proposed tip for a conflict, with GitHub's line in its why, before any
    merge is tried (`phases.pending`, `conflict_kept.py`); None otherwise."""
    refused = conflict_kept.kept(landing)
    if refused is None:
        return None
    why = f"GitHub refused the merge of this tip: {refused.line}"
    return Due(step="start", why=f"{why}: a new round onto the base")
