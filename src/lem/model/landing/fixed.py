"""Whether a due `start`, `base` or `checks` is the fixed kind, which the session's one
background command `lem land run` takes (the plan's step 5, 2026-12-02: "the three steps before
the review: the session's one command takes them"), or why it needs a judgment or the owner:
`judged(record, world, step)`.

The command takes the three steps of a task `ready` or `landing` whose landing prepares, with no
hold, that is no feature and no part of one, and on which no builder works (a builder's span is
open): a start of a worktree that is there and clean, on a branch Lem may push, with a command of
the checks; a base with no rebase or merge in progress, no commit of a teammate on origin's
branch, no conflict that waits for its builder, no setup of the worktree that waits (one that
failed, or a move a stop cut), no conflict of git's merge of the tip onto origin's base, and a
commit of its own; and checks with no run on record for this tip but a passed one. The owner's
stop of the checks holds on its tip, before `base` and `checks`: the newest end of the checks
says `stopped` for the tip of now (`CheckEnd.tip`, which a stop at the gate writes too), and
only a new tip, such as a repair's commit, lets the command go on. Each other case is a
judgment or the owner's: the command stops there and says it, and the session takes the step,
never a run again on that tip.
"""

from typing import TYPE_CHECKING

from lem.model.landing import base, start_said
from lem.model.landing.invariants import protected
from lem.records.journal.landing import CheckEnd
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.record import Record

STEPS = frozenset(("start", "base", "checks"))
# The statuses of a landing that prepares, in which the command takes the three steps.
STATUSES = frozenset(("ready", "landing"))
BUILDER = "builder"
STOPPED = "the owner stopped the checks on this tip"
FEATURE = "a feature lands by the steps of `stages/feature.md`"
PART = "a part of a feature lands by the steps of `stages/feature.md`"


def judged(record: Record, world: World, step: str) -> str | None:
    """Why the due `step`, one of STEPS, needs a judgment or the owner; None for the fixed kind,
    which `lem land run` takes."""
    feature = None if world.feature is None else FEATURE
    return kept(record) or feature or stepped(record, world, step)


def stepped(record: Record, world: World, step: str) -> str | None:
    """Why the step itself needs a judgment or the owner, by what it is."""
    if step == "start":
        return started(record, world)
    if stopped(record, world):
        return STOPPED
    return based(record, world) if step == "base" else checked(record, world)


def kept(record: Record) -> str | None:
    """Why no step of the task is the command's now, from its record alone: its status, its
    phase, its hold, a part of a feature, or a builder at work (its span is open)."""
    task = record.task
    phase = (record.landing or Landing()).phase
    if task.status not in STATUSES or phase != "preparing":
        return f"the task is {task.status}, and its landing is {phase}"
    if task.hold is not None:
        return "the task has a hold"
    if task.part_of:
        return PART
    builders = (span for span in task.spans if span.name == BUILDER)
    if any(span.end is None for span in builders):
        return "a builder works on the task: its span is open"
    return None


def started(record: Record, world: World) -> str | None:
    """Why the start needs the session: a worktree that is gone or holds changes, a branch Lem
    may not push, or no command of the checks."""
    refused = start_said.unready(record, world) or protected(
        world.branch, world.rules, "pushes"
    )
    if refused is not None:
        return refused.why
    if not world.rules.commands:
        return "the settings name no command of the checks"
    return None


def based(record: Record, world: World) -> str | None:
    """Why the base needs the session or the owner: what `base` refuses, a conflict, a conflict
    that waits for its builder, a setup that waits, or a branch with no commit of its own."""
    landing = record.landing or Landing()
    waiting = landing.resolution
    found = (
        (world.rebasing or world.merging, "a rebase or a merge is in progress"),
        (base.foreign(landing, world), "origin's branch has a commit Lem did not push"),
        (
            waiting is not None and waiting.after == waiting.before,
            "a conflict with the base waits for its builder",
        ),
        (landing.setup_due is not None, "a setup of the worktree waits"),
        (world.base_conflict, base.CONFLICT),
        (world.tip in {None, world.base}, "the branch has no commit of its own"),
        (
            protected(world.branch, world.rules, "pushes") is not None,
            "a protected branch",
        ),
    )
    return next((why for hit, why in found if hit), None)


def checked(record: Record, world: World) -> str | None:
    """Why the checks need the session: the last run on this tip did not pass."""
    found = (record.landing or Landing()).checked
    if found is None or found.outcome == "passed":
        return None
    if found.tip != world.tip and not world.items_from(found.tip):
        return None
    return f"the last run of the checks on this tip is {found.outcome}"


def stopped(record: Record, world: World) -> bool:
    """Whether the newest end of the checks is the owner's stop on the tip of now."""
    ends = [entry for entry in record.journal if isinstance(entry, CheckEnd)]
    if not ends or ends[-1].outcome != "stopped":
        return False
    tip = ends[-1].tip
    return tip is not None and tip == world.tip
