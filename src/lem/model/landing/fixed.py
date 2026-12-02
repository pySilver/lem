"""Whether a due `start`, `base` or `checks` is the fixed kind, which the session's one
background command `lem land run` takes (the plan's step 5, 2026-12-02: "the three steps before
the review: the session's one command takes them"), or why it needs a judgment or the owner:
`judged(record, world, step)`.

The command takes the three steps of a task `ready` or `landing` whose landing prepares, with no
hold, that is no feature and no part of one. A step's own refusal (a worktree with changes, a
conflict, a failed setup, a teammate's commit) stops the command with that refusal; this rule
holds only what no step refuses by itself: checks again on a tip whose last run was red, refused
or stopped, and the owner's stop of the checks on its tip, before `base` and `checks`. The
newest end of the checks says `stopped` for the tip of now (`CheckEnd.tip`, which a stop at the
gate writes too), and only a new tip, such as a repair's commit, lets the command go on.
"""

from typing import TYPE_CHECKING

from lem.records.journal.landing import CheckEnd
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.record import Record

STEPS = frozenset(("start", "base", "checks"))
# The statuses of a landing that prepares, in which the command takes the three steps.
STATUSES = frozenset(("ready", "landing"))
STOPPED = "the owner stopped the checks on this tip"
FEATURE = "a feature lands by the steps of `stages/feature.md`"
PART = "a part of a feature lands by the steps of `stages/feature.md`"


def judged(record: Record, world: World, step: str) -> str | None:
    """Why the due `step`, one of STEPS, needs a judgment or the owner; None for the fixed kind,
    which `lem land run` takes."""
    feature = None if world.feature is None else FEATURE
    return kept(record) or feature or stepped(record, world, step)


def stepped(record: Record, world: World, step: str) -> str | None:
    """Why the step needs a judgment or the owner that its own refusal would not give."""
    if step == "start":
        return None
    if stopped(record, world):
        return STOPPED
    return checked(record, world) if step == "checks" else None


def kept(record: Record) -> str | None:
    """Why no step of the task is the command's now, from its record alone: its status, its
    phase, its hold, or a part of a feature."""
    task = record.task
    phase = (record.landing or Landing()).phase
    if task.status not in STATUSES or phase != "preparing":
        return f"the task is {task.status}, and its landing is {phase}"
    if task.hold is not None:
        return "the task has a hold"
    return PART if task.part_of else None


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
