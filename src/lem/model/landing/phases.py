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
    """The first step whose evidence fails. Check an owner-only refusal and any merge already on
    the forge before the repair limit and review stop. No fix, new round or proposal may pass a
    stop that waits for him.
    """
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
    """Settle a known forge answer and the review stop before retrying an intent. Settle the intent
    before another round. Honor a park, block or pending owner repair so no rebase leaves it
    out. Check `proposed_again` before conflict, recheck and behind rounds.
    """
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
    """An open request takes the owner-only wait, what the merge call left and any pending repair
    first. Check for a conflict, behind head, moved tip or another round before the merge read
    and merge.
    """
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
    """Give the step the record settles alone. A task moved out of landing can still owe the review
    stop (`review_stop.stopped`). Return None while preparation or an open request needs git or
    the forge.
    """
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
