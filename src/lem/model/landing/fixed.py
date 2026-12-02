"""Whether a due `start`, `base` or `checks` is the fixed kind, which the board's server takes
(the plan's step 5, 2026-12-01: "Code takes each fixed step of a landing; an agent is asked
only to judge"), or why it needs the task's session: `judged(record, world, step)`.

The server takes the three steps of a task `ready` or `landing` whose landing prepares, with no
hold, that is no feature and on which no builder works (a builder's span is open): a start of a
worktree that is there and clean, on a branch Lem may push, with a command of the checks; a base
with no rebase or merge in progress, no commit of a teammate on origin's branch, no conflict
that waits for its builder, no setup of the worktree that waits (one that failed, or a move a
stop cut), no conflict of git's merge of the tip onto origin's base, and a commit of its own;
and checks with no run on record for this tip but a passed one. Each other case is a judgment
or the owner's, and the session takes it as it took every step before: a red, refused or
stopped run on this tip goes to the repair builder or the word that stopped it, never to a run
again. A refusal that the record does not show (a HEAD off the task's branch, git's refusal of
a rebase) is the server's to find; the session's wait gives it to the session when the step
stays due (`app/landing/next_wait.py`).
"""

from typing import TYPE_CHECKING

from lem.model.landing import base, start_said
from lem.model.landing.invariants import protected
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.record import Record

STEPS = frozenset(("start", "base", "checks"))
# The statuses of a landing that prepares, in which the server takes the three steps.
STATUSES = frozenset(("ready", "landing"))
BUILDER = "builder"


def judged(record: Record, world: World, step: str) -> str | None:
    """Why the due `step`, one of STEPS, is the session's; None for the fixed kind, which the
    board's server takes."""
    reason = kept(record)
    if reason is not None:
        return reason
    if world.feature is not None:
        return "a feature lands by the steps of `stages/feature.md`"
    if step == "start":
        return started(record, world)
    if step == "base":
        return based(record, world)
    return checked(record, world)


def kept(record: Record) -> str | None:
    """Why no step of the task is the server's now, from its record alone: its status, its
    phase, its hold, or a builder at work."""
    task = record.task
    phase = (record.landing or Landing()).phase
    if task.status not in STATUSES or phase != "preparing":
        return f"the task is {task.status}, and its landing is {phase}"
    if task.hold is not None:
        return "the task has a hold"
    if working(record):
        return "a builder works on the task: its span is open"
    return None


def working(record: Record) -> bool:
    """Whether a builder's span of the task is open."""
    builders = (span for span in record.task.spans if span.name == BUILDER)
    return any(span.end is None for span in builders)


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
    """Why the base needs the session or the owner: what `base` refuses, a conflict, a setup
    that waits, or a branch with no commit of its own."""
    landing = record.landing or Landing()
    found = (
        (world.rebasing or world.merging, "a rebase or a merge is in progress"),
        (base.foreign(landing, world), "origin's branch has a commit Lem did not push"),
        (resolving(landing), "a conflict with the base waits for its builder"),
        (landing.setup_due is not None, "a setup of the worktree waits"),
        (world.base_conflict, base.CONFLICT),
        (world.tip in {None, world.base}, "the branch has no commit of its own"),
        (
            protected(world.branch, world.rules, "pushes") is not None,
            "a protected branch",
        ),
    )
    return next((why for hit, why in found if hit), None)


def resolving(landing: Landing) -> bool:
    """Whether a conflict with the base waits for a builder's resolution."""
    found = landing.resolution
    return found is not None and found.after == found.before


def checked(record: Record, world: World) -> str | None:
    """Why the checks need the session: the last run on this tip did not pass."""
    found = (record.landing or Landing()).checked
    if found is None or found.outcome == "passed":
        return None
    if found.tip != world.tip and not world.items_from(found.tip):
        return None
    return f"the last run of the checks on this tip is {found.outcome}"
