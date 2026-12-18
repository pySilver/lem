"""The due step of a task and who takes it, from the record and `looks.Look`, so that the board
reads no git and no forge. `phases.settled` decides first. For an open request
`merging.merge_wait` takes the proposed tip and the base as last fetched.

The distinctions of `lem land next` stay: a wait for the repair's words or its builder, a gap
named until its builder starts, a queued merge recorded, and a lost reply that asks the owner to
check GitHub. Only the world names a preparing landing's step, except in a round the server
opened, where the record gives it (`record_step.preparing`). Who takes any step reads the look's
merge basis (`facts_of`): the task at the front, origin's base, who lands and the feature.
"""

from typing import TYPE_CHECKING

from lem.model.landing import (
    careful_words,
    front_round,
    merge_approval,
    merge_gap,
    phases,
    review_stop,
    taker,
    waits_for,
)
from lem.model.landing.owner_repair import session_step as repair_step
from lem.model.landing.record_step import preparing
from lem.model.landing.world import Due
from lem.model.owner import merging
from lem.model.task import sync

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.model.landing.world import Actor
    from lem.model.owner.looks import Look
    from lem.records.task import Task

# The wait behind the front of the merge line, and the wait of a parked task.
WAITS = Due(
    step="wait", why="the merge waits: behind the front of the line, or for a resume"
)
OWNER = Due(step="merge", why="the merge waits for the owner", by="owner")
READS = Due(step="merge-review", why="no read of the merge agent covers this tip")
ROUND = Due(step="start", why="a new round is due")
QUEUED = Due(
    step="merged",
    why="GitHub's merge queue took the merge call: its bookkeeping is due",
)


def due_of(look: Look) -> Due | None:
    """Read the due step without git. Preparation needs the world except in a round the server
    opened (`front_round.opened`). Check holds and a pending owner repair before giving a merge
    of its tip.
    """
    record = look.record
    settled = phases.settled(record)
    if settled is None and front_round.opened(record) is not None:
        return preparing(record)
    if settled is not None or record.task.status != "open":
        return settled
    held = waits_for.due(record) or review_stop.stopped(record)
    return held or repair(look) or opened(look)


def opened(look: Look) -> Due:
    """The due step of an open pull request, by who its merge waits for."""
    wait = merging.merge_wait(look)
    queued = (
        look.record.landing is not None and look.record.landing.accepted is not None
    )
    if wait == merging.MERGES and queued:
        return QUEUED
    if wait == merging.MERGES:
        standing = merge_approval.stands(look.record).standing is not None
        by = "owner" if standing else "merger"
        why = "the board's server merges it"
        return Due(step="merge", why=why, by=by, standing=standing)
    if wait == merging.RELANDS:
        return gap(look) or ROUND
    if wait == "reads":
        return READS
    return OWNER if wait == merging.OWNER else WAITS


def repair(look: Look) -> Due | None:
    """The wait of the owner's repair at the merge call of the proposed tip while it has not
    ended (`merging.repairing`): for his words of what to repair, for its builder, or for the
    session's end of it, as `lem land next` names it (`owner_repair.session_step`); None while
    none runs. Nothing merges the tip meanwhile, so no merge of his is due."""
    if merging.repairing(look) is None:
        return None
    return repair_step(look.record)


def gap(look: Look) -> Due | None:
    """The gap a read names while it is the task's session's: `gap` while it is due for a
    builder, a `wait` while its builder works (`merge_gap.session_step`); None when no gap is
    the session's, and while the owner's careful word after the proposal asks a new round
    first, as the landing's rule does (`phases`)."""
    if careful_words.after_proposal(look.record) or not merging.gap_of_session(look):
        return None
    return merge_gap.session_step(look.record, merging.counted(look))


def facts_of(look: Look, tasks: Iterable[Task] = ()) -> taker.Facts:
    """What the rule reads beside the record: whether a part names the task, from the merge
    basis and, for a landed task's cleanup alone, from the tasks `tasks` in hand; and for the
    front's run the task at the front, origin's base, who lands and whether a part names the
    task, from the merge basis, with no read of git for the proof of the same change."""
    task, basis = look.record.task, look.basis
    landed = task.status == "landed"
    feature = basis.feature or (landed and sync.named(task.slug, tasks))
    front = front_round.Seen(
        holder=basis.front, base=basis.base, land=basis.land, feature=basis.feature
    )
    return taker.Facts(feature=feature, front=front)


def actor_of(look: Look, tasks: Iterable[Task] = ()) -> Actor | None:
    """Who takes the task's due step now."""
    return taker.actor(look.record, due_of(look), facts_of(look, tasks))


def server_merges(look: Look) -> bool:
    """Whether the merge, or the bookkeeping of a merge GitHub's queue took, is the task's due
    step and the board's server takes it."""
    found = due_of(look)
    if found is None or found.step not in {"merge", "merged"}:
        return False
    return taker.actor(look.record, found, facts_of(look)) == taker.SERVER


def serves_front(look: Look, tasks: Iterable[Task] = ()) -> bool:
    """Whether the task's due step is one of the front's run on a moved base and the board's
    server takes it (`front_round.STEPS`): the front duty starts its run then, and the task
    has no row of its session."""
    found = due_of(look)
    if found is None or found.step not in front_round.STEPS:
        return False
    return taker.actor(look.record, found, facts_of(look, tasks)) == taker.SERVER
