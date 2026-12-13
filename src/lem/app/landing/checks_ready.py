"""What the checks do before their first command (`land.checks_ready` and the gate's end in
`land.checks_run` on `main`): refuse a run with no command, refuse a run whose criteria may
not run, give the polish pass back when the tip lost it, and wait at the gate for a place of the
machine, which the run holds until it ends, where a stop ends the run before it began. Between
the first refusal and the others the criteria file is taken into the record (`checks_take.py`).
Every write reads the record as it is now: the gate and the criteria's check write it while the
step runs.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.landing import changes, checks_criteria, checks_gate, checks_record
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.landing import checks, checks_said
from lem.records.journal.landing import CheckEnd
from lem.store import tasks

if TYPE_CHECKING:
    from lem.app.landing import frame
    from lem.records.base import Moment, Sha
    from lem.records.record import Record


def written(context: frame.Context, change: tasks.Change) -> Record:
    """Write `change` over the task's record as it is now, read and written in one hold of its
    lock (`tasks.applied`)."""
    return tasks.applied(context.workspace.state, context.record.task.slug, change)


def decided(context: frame.Context) -> None:
    """Refuse a run with no command, or none due."""
    refused = checks.decide(context.record, context.world)
    if refused is not None:
        raise refused


def ready(context: frame.Context) -> None:
    """Refuse a run whose criteria may not run, and one whose tip lost the polish pass, which
    is then due again; `context` holds the record the take gave back."""
    record = context.record
    found = checks_criteria.inputs(context.workspace, record)
    checks_criteria.checked(context.workspace, record, found)
    in_tip = polish_in_tip(context)
    refused = checks.unpolished(record, in_tip=in_tip)
    if refused is not None:
        written(context, checks_record.unpolished)
        raise refused


def polish_in_tip(context: frame.Context) -> bool:
    """Whether the tip holds the last commit of a polish pass that is done, or none is."""
    landing = context.record.landing
    polish = None if landing is None else landing.polished
    if polish is None or polish.after is None:
        return True
    tip = context.world.tip or ""
    return context.ports.git.is_ancestor(context.worktree, polish.after, tip)


def began(record: Record, *, at: Moment) -> Record:
    """The record with the checks' span begun and no earlier run in force: a run cut off with
    no chance to clean up leaves none for its tip either."""
    cleared = changes.landing(record, checked=None)
    return checks_record.begun(cleared, name="checks", at=at)


def stopped_before(
    record: Record, *, at: Moment, tip: Sha | None, run: str | None = None
) -> Record:
    """The record with the run's one end, stopped before its first command, on the tip `tip`
    it was to run on, so that the owner's stop holds on that tip (`model/landing/fixed.py`),
    with the run id `run` of the checks' step lock, which no run on record carries: the run
    kept from before is not this end's (`model/landing/checks_result.py`)."""
    said = checks_said.ended(record.task.slug, "stopped")
    end = CheckEnd(at=at, outcome="stopped", say=said, tip=tip, run=run)
    return changes.noted(record, end)


def gated(context: frame.Context) -> checks_gate.Gate:
    """Wait at the gate, and give it with the run's place, which its caller frees however the
    run ends; a stop at the gate ends the run before its first command."""
    workspace, slug = context.workspace, context.record.task.slug
    gate = checks_gate.landing(slug, workspace, run=context.run)
    try:
        gate.passed()
    except InterruptedError:
        gate.freed()
        stop = partial(
            stopped_before, at=clock.now(), tip=context.world.tip, run=context.run
        )
        written(context, stop)
        raise Refusal(
            "stopped",
            "the checks were stopped before their first command",
            f"`lem land checks {slug}` runs them again",
        ) from None
    return gate
