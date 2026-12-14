"""The due step of a landing, derived from the record's evidence and the world gathered now
(`landing.md` B and C): `due(record, world) -> Due`.

Inside an explicit phase the due step is the first whose evidence does not hold. Nothing here
remembers what the last step did: a step cut off after its effect and before its record is due
again, and finds its effect in the world. A hold of a refusal that only the owner clears
(`waits_for.py`) comes ahead of every step of a landing that prepares, of an open request and
of the bookkeeping and the cleanup after the forge's merge: the landing waits on it.
"""

from typing import TYPE_CHECKING

from lem.model.landing import (
    base,
    checks,
    filing,
    merge,
    propose,
    reconcile,
    review,
    start,
)
from lem.model.landing.careful_words import after_proposal
from lem.model.landing.merge_evidence import hold_refusal
from lem.model.landing.merge_front import resumes
from lem.model.landing.mergeread import another_round, latest
from lem.model.landing.moved_base import conflict_due, round_due
from lem.model.landing.owner_repair import before_round
from lem.model.landing.review_fix import holds as repair_holds
from lem.model.landing.review_stop import ahead, stopped
from lem.model.landing.setup_due import holds as setup_holds
from lem.model.landing.waits_for import due as held_due
from lem.model.landing.world import Due, Rule, World
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.records.record import Record

# The rows of `preparing`, in their order (`landing.md` C). `propose.holds` names the step
# `explainer` first (`explainer_row.py`), until the page and the picture of the tip are made.
PREPARING: tuple[Rule, ...] = (
    start.holds,
    base.holds,
    setup_holds,
    repair_holds,
    checks.polished,
    checks.holds,
    review.holds,
    filing.holds,
    propose.holds,
)
MERGED = "merged"
LANDS = frozenset(("ready", "landing", "open", "landed"))
# A task that ended with no landing, whose worktree and branch `clean` removes.
ENDS = frozenset(("dropped", "answered"))


def preparing(record: Record, world: World) -> Due:
    """The first row of `preparing` whose evidence does not hold; first of all, the wait on a
    hold of a refusal that only the owner clears (`waits_for.due`); then a pull request on
    record that the forge merged meanwhile (the owner's merge on GitHub while a new round runs
    its checks, `main:land.cmd_merged`), whose bookkeeping comes before any row. A request
    closed meanwhile is refused by `propose`, which names `merged`, taken beside it
    (`app/landing/merged.py: admits`). Then the repair limit, then the stop after review
    rounds that keep leaving a must-fix (`review_stop.ahead`): no fix, round, start or
    proposal is due before the owner's answer."""
    held = held_due(record)
    if held is not None:
        return held
    pull = world.pull
    if (record.landing or Landing()).pull and pull and pull.state == MERGED:
        return Due(step=MERGED, why="the forge shows the pull request merged")
    waits = ahead(record)
    if waits is not None:
        return waits
    for rule in PREPARING:
        found = rule(record, world)
        if isinstance(found, Due):
            return found
    # The proposal is always due in the preparing phase.
    return Due(  # pragma: no mutate
        step="wait",  # pragma: no mutate
        why="every step holds: the forge has the pull request",  # pragma: no mutate
    )


def pending(record: Record, world: World, landing: Landing) -> Due | None:
    """Settle a known forge answer first, then the stop after review rounds that keep leaving
    a must-fix, before any retry of an intent. Settle that intent before starting a new round
    for an answered stop. Then honor the park or seat block, then the owner's repair at the
    merge call of the proposed tip while its builder committed nothing, which no new round of
    that tip may leave out (`before_round`); last, a new round onto the base
    after GitHub refused the merge agent's merge of the proposed tip for a conflict
    (`moved_base.conflict_due`), the recheck of a standing approval on a moved base, or its
    wait behind the front of the merge line, and a new round for a pull request that GitHub
    shows behind its base, before any merge is tried (`moved_base.round_due`). A new round for
    the proposed tip whose checks a failed run of the criteria's tests undid, or whose later
    run waits for its short read (`proposed_again`), comes before those."""
    left = reconcile.pending(landing, world)
    found = stopped(record)
    retry = found is None or found.step == start.STEP
    if left is not None and (
        left.step != merge.STEP or (landing.intent is not None and retry)
    ):
        return left
    refused = hold_refusal(record)
    if found is None and refused is not None:
        found = Due(step="wait", why=f"{refused.why}; {refused.fix}")
    found = found or before_round(record, world)
    if found is not None:
        return found
    if after_proposal(record):
        return Due(
            step=start.STEP, why="the owner called the request careful: a new round"
        )
    renewed = proposed_again(record, world, landing)
    if renewed is not None:
        return renewed
    return left or conflict_due(landing) or resumes(record, world) or round_due(world)


def proposed_again(record: Record, world: World, landing: Landing) -> Due | None:
    """A new round for the proposed tip as it is: its checks are due again (a run of the
    criteria's tests on it did not hold, `checks.holds`), or a later run that holds waits for
    the short read of what it printed on the branch, which only a round gives
    (`review.renewal`). None for a tip that moved, which `opened` gives its own round."""
    proposed = landing.proposed
    if proposed is None or proposed.tip != world.tip:
        return None
    checked = checks.holds(record, world)
    if isinstance(checked, Due):
        return Due(step=start.STEP, why=f"{checked.why}: a new round")
    if review.renewal(record, world):
        return Due(step=start.STEP, why=f"{review.LATER_RUN}: a new round")
    return None


def opened(record: Record, world: World) -> Due:
    """The due step of an open pull request: the wait on a hold of a refusal that only the
    owner clears (`waits_for.due`), what a merge call left, the owner's repair at the merge
    call while its builder committed nothing (`owner_repair.before_round`), a new round (a
    conflict for which GitHub refused the merge agent's merge, a pull request that GitHub shows
    behind its base, a tip that moved, a read that says another round), the merge agent's read,
    then the merge."""
    landing = record.landing or Landing()
    left = held_due(record) or pending(record, world, landing)
    if left is not None:
        return left
    proposed = landing.proposed
    if proposed is None or proposed.tip != world.tip:
        return Due(step="start", why="the tip moved after the proposal: a new round")
    if another_round(landing) is not None:
        why = (
            "the merge agent's read of this tip says the moved base needs another round"
        )
        return Due(step="start", why=f"{why}: a new round")
    covered = latest(landing, world.base_tree)
    if covered is None and merge.kept(record, world) is None:
        why = "no read of the merge agent covers this tip on origin's base as it is now"
        return Due(step="merge-review", why=why)
    return merge.due(record, world)


def settled(record: Record) -> Due | None:
    """The due step that the record alone decides, with no look at git or the forge: a task
    not ready to land, one that ended, a landing after the forge's merge; None while the
    landing prepares or its pull request is open, which the world decides. A task not ready to
    land that a move of the release before took out of its landing after the stop's round
    gets the stop after review rounds that keep leaving a must-fix (`review_stop.stopped`)
    while its rule holds; else nothing until it is ready."""
    landing = record.landing or Landing()
    status = record.task.status
    if status in ENDS:
        return ended(landing)
    if status not in LANDS:
        return stopped(record, out=True) or Due(
            step="none", why=f"the task is {status}: it lands once it is ready"
        )
    if landing.phase in {"merged", "ended"}:
        return after(record)
    return None


def due(record: Record, world: World) -> Due:
    """The step that is due for the task now, and why."""
    found = settled(record)
    if found is not None:
        return found
    if (record.landing or Landing()).phase == "open":
        return opened(record, world)
    return preparing(record, world)


def ended(landing: Landing) -> Due:
    """The step of a task dropped or answered: its cleanup, then nothing."""
    if landing.phase == "ended":
        return Due(step="done", why="the task ended, and its cleanup ran")
    return Due(step="clean", why="the task ended: its worktree goes")


def after(record: Record) -> Due:
    """The steps after the forge's merge: its bookkeeping, the cleanup, the end; the wait on a
    hold of a refusal that only the owner clears (`waits_for.due`) before the bookkeeping and
    the cleanup."""
    landing = record.landing or Landing()
    if landing.phase == "ended":
        return Due(step="done", why="the landing ended")
    held = held_due(record)
    if held is not None:
        return held
    if record.task.status != "landed":
        return Due(step="merged", why="the forge merged it: its bookkeeping is due")
    return Due(step="clean", why="it landed: its worktree and branch go")
