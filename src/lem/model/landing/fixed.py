"""Whether a due `start`, `base` or `checks` is the fixed kind, which the session's one
background command `lem land run` takes (the plan's step 5, 2026-12-02: "the three steps before
the review: the session's one command takes them"), or why it needs a judgment or the owner:
`judged(record, world, step)`.

The command takes the three steps of a task `ready` or `landing` whose landing prepares, with no
hold, that is no feature and no part of one. A step's own refusal (a worktree with changes, a
conflict, a failed setup, a teammate's commit) stops the command with that refusal; this rule
holds only what no step refuses by itself, and reads one fact for it: the newest end of the
checks when it holds the task (`holding`): red, stopped, or refused after its commands ran, on
the tip of now. It holds `base` as it holds `checks`, so that a move of origin's base does not
take the task past its repair or the owner's stop; a new commit of the task (its repair) ends
it, the block "the base is red" after a red run ends that run's hold, and the owner's word to go
on after his stop (`go_on`) ends a stop. A stop at the gate that names no tip (an earlier
Lem wrote it so) holds while it is the newest end and no run began after it: which tip it
stopped is unknown, and unknown is the safe side. The command prints the end that holds.

A step is taken only by its actor
(`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, task 3): the session's
command takes no step that the rule of `taker.py` gives the board's server, and says that the
server takes it; the server's run (`lem land run --front`) takes only the steps of its run at the
front of the merge line that the rule gives it (`SERVED`: the start of the open task at the
front, then `base`, `checks`, `explainer` and `propose`).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing import front_round, phases, taker
from lem.model.task import red_base
from lem.records.journal.landing import CheckEnd
from lem.records.journal.task import StateNoted
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.model.landing.world import Due, World
    from lem.records.record import Record

STEPS = frozenset(("start", "base", "checks"))
# The steps of the board's server's run at the front of the merge line, which `lem land run
# --front` takes (`front_round.STEPS`).
SERVED = front_round.STEPS
# The statuses of a landing that prepares, in which the command takes the three steps.
STATUSES = frozenset(("ready", "landing"))
STOPPED = "the owner stopped the checks on this tip"
# The end of the checks that the owner stopped, and the span a run of the checks begins.
STOP = "stopped"
CHECKS = "checks"
FEATURE = "a feature lands by the steps of `stages/feature.md`"
TAKES = "the session takes it"
SERVES = "the board's server takes it in its run at the front of the merge line"
PART = "a part of a feature lands by the steps of `stages/feature.md`"


def judged(
    record: Record,
    world: World,
    step: str,
    *,
    go_on: bool = False,
    server: bool = False,
) -> str | None:
    """Why the due `step`, one of STEPS, needs a judgment or the owner; None for the fixed kind,
    which `lem land run` takes. `go_on` is the owner's word to go on after his stop; `server`
    says that the board's server's run asks, which takes the start of an open task too."""
    feature = None if world.feature is None else FEATURE
    found = kept(record, server=server) or feature
    return found or stepped(record, world, step, go_on=go_on)


def stepped(record: Record, world: World, step: str, *, go_on: bool) -> str | None:
    """Why the step needs a judgment or the owner that its own refusal would not give: the end
    of the checks that holds the task, for `base` and `checks`."""
    end = None if step == "start" else holding(record, world)
    if end is None or (go_on and end.outcome == STOP):
        return None
    if end.outcome == STOP:
        return STOPPED
    return f"the last run of the checks on this tip is {end.outcome}"


def kept(record: Record, *, server: bool = False) -> str | None:
    """Why no step of the task is the command's now, from its record alone: its status, its
    phase, its hold, or a part of a feature. The board's server's run (`server`) takes the
    start of an open task too, whose pull request is open, as the rule of the front's run
    gives it (`front_round.starts`)."""
    task = record.task
    phase = (record.landing or Landing()).phase
    opened = server and task.status == "open" and phase == "open"
    if not opened and (task.status not in STATUSES or phase != "preparing"):
        return f"the task is {task.status}, and its landing is {phase}"
    if task.hold is not None:
        return "the task has a hold"
    return PART if task.part_of else None


def holding(record: Record, world: World) -> CheckEnd | None:
    """The newest end of the checks when it holds the task: red, refused after its commands ran,
    or stopped, on the tip of now (or on the tip that only the items `file` committed lead
    from), or a stop that names no tip while no run began after it; else None. A refusal before
    the commands (the criteria's words or tests, the bar, read in about a second) holds nothing:
    the command takes the step again and gives the refusal of now. A red run that the session
    judged the base's (the block "the base is red" after it) holds nothing either."""
    return held_on(record, world.tip, world.items_from)


def held_on(
    record: Record, tip: str | None, joined: Callable[[str], bool]
) -> CheckEnd | None:
    """The newest end of the checks when it holds the task on the tip `tip`, or on a tip that
    `joined` says only the items `file` committed lead from, by the rule of `holding`; the
    world gives both there, and `lem land next SLUG --record` the newest tip on record."""
    ends = [entry for entry in record.journal if isinstance(entry, CheckEnd)]
    end = ends[-1] if ends else None
    if end is None or not held_by(record, end):
        return None
    if end.tip is None:
        return end if end.outcome == STOP and not begun(record, end) else None
    here = end.tip == tip or joined(end.tip)
    return end if here else None


def held_by(record: Record, end: CheckEnd) -> bool:
    """Whether the end `end` is of a kind that holds the task, whatever its tip: red unless the
    session judged it the base's (the block "the base is red" after it, `lem task red-base`),
    refused after its commands ran, or stopped."""
    if end.outcome == "red":
        states = (entry for entry in record.journal if isinstance(entry, StateNoted))
        blocks = (state for state in states if state.line == red_base.WHY)
        after = (state for state in blocks if state.at >= end.at)
        return not any(state.hold == "blocked" for state in after)
    if end.outcome == "refused":
        return bool(end.commands)
    return end.outcome == STOP


def begun(record: Record, end: CheckEnd) -> bool:
    """Whether a run of the checks began after the end `end`."""
    spans = (span for span in record.task.spans if span.name == CHECKS)
    return any(span.start > end.at for span in spans)


def taking(
    record: Record,
    world: World,
    *,
    go_on: bool = False,
    seen: front_round.Seen | None = None,
    server: bool = False,
) -> tuple[Due, bool]:
    """The due step with who takes it by the rule of `taker.py`, with the facts of the front's
    run `seen` (none gathered where None), and whether the command may take it: for the
    session, a start, base or checks of the fixed kind that the rule does not give the board's
    server; for the server's run (`server`), a step of its run that the rule gives it. One it
    may not take says why after its own why."""
    front = seen or front_round.Seen()
    facts = taker.Facts(feature=world.feature is not None, front=front)
    due = taker.taken(record, phases.due(record, world), facts)
    if due.step not in steps_of(server=server):
        return due, False
    why = refusal(record, world, due, go_on=go_on, server=server)
    if why is None:
        return due, True
    return replace(due, why=f"{due.why}; {why}"), False


def steps_of(*, server: bool) -> frozenset[str]:
    """The steps the command takes: the server's run's (`server`), else the session's."""
    return SERVED if server else STEPS


def refusal(
    record: Record, world: World, due: Due, *, go_on: bool, server: bool
) -> str | None:
    """Why the caller may not take the due step `due`: another takes it by the rule of
    `taker.py` (`elsewhere`), or it needs a judgment or the owner (`judged`); None when it may.
    The command asks it at its look, and again under the step's lock."""
    other = elsewhere(due, server=server)
    if other is not None:
        return other
    why = judged(record, world, due.step, go_on=go_on, server=server)
    return None if why is None else f"{TAKES}: {why}"


def elsewhere(due: Due, *, server: bool) -> str | None:
    """Who takes the step `due` when it is not the caller's by the rule of `taker.py`: the
    session for the server's run (`server`), and the server for the session's command; None
    when it is the caller's. So a session's `lem land run` between two steps of the server's
    run takes none of them, whatever the step locks hold at that moment."""
    served = due.actor == taker.SERVER
    if served == server:
        return None
    return SERVES if served else TAKES
