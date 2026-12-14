"""The due step of a task and who takes it, as the list of what waits and the server's merge read
them: from the record and the last look at the world (`looks.Look`), with no read of git or the
forge, by the rule of `model/landing/taker.py`.

What the record alone decides is `phases.settled`, the rule of `lem land next`. The step of an open
pull request follows who its merge waits for (`merging.merge_wait`), which reads origin's base as
it was last fetched and takes the proposed tip as the tip: `reads` is the merge agent's read,
`relands` a new round, the gap a read names or the builder of the owner's repair, `merges` the
server's merge, `owner` his merge, and `front` a wait behind the front of the merge line. Four
cases are kept as `lem land next` names them: the owner's repair at the merge call of the
proposed tip is a `wait` while it has not ended (`owner_repair.session_step`), for his words of
what to repair or for its builder, and no merge of his; the gap a read names is `gap` while it is
due and a `wait` while its builder works; a merge call that GitHub's merge queue took is `merged`,
the server's bookkeeping; a merge call on record with no answer (the reply was lost) stays his
merge, whose row asks him to check GitHub. A landing that prepares has a step that only the world
names (None here), and it is the session's; but a round that opens with the server's start line
(`front_round.opened`) has the record's row (`record_step.preparing`), which the rule gives to the
server while the server's run takes it. The rule reads the task at the front, origin's base and
who lands from the look's merge basis.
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
    """The task's due step from its record and the last look; None for a landing that
    prepares, whose step only the world names, but the record's row of a round that the
    server's run opened (`front_round.opened`). The wait on a hold of a refusal that only the
    owner clears (`waits_for.due`), then the stop after review rounds that keep leaving a
    must-fix, come before the due step of an open request (`opened`), so that no merge of the
    owner's or the server's is due beside the hold; then the wait of the owner's repair at the
    merge call of the proposed tip while it has not ended (`repair`), so that no merge of that
    tip is due."""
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
