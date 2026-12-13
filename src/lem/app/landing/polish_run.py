"""The run of the criteria's tests at `lem land polish SLUG --done` (`land.cmd_polish` on `main`),
only when the pass committed anything. It holds a place of the machine, after the gate, as a
landing's run does (`checks_gate.py`), only when the criteria name a test: a run with no test
is still checked against the plan and recorded, and waits for no place. A red run is judged by
kind (`checks_again.at_done`): its tests that fail on the branch run again at the pass's start,
and those red there too are the base's, on the landing's record, and not the pass's.
"""

from contextlib import ExitStack
from typing import TYPE_CHECKING

from lem.app.landing import (
    checks_again,
    checks_criteria,
    checks_gate,
    checks_plan,
    checks_tellers,
)
from lem.model.landing import checks_red
from lem.records.landing.start import PassRun

if TYPE_CHECKING:
    from lem.app.landing import frame


def run_of(context: frame.Context, commits: int, before: str) -> PassRun | None:
    """The pass's run of the criteria's tests, when it committed anything; refused when they
    do not hold, by kind (`checks_again.at_done`): a test red at `before`, the pass's start,
    too is the base's, and goes on the landing's record. The run holds a place only when the
    record's criteria name a test (`placed`). With no commit no test runs, and the criteria
    on record are only checked against the plan at the tip."""
    if not commits:
        checks_plan.verified(
            context.worktree,
            context.record,
            checks_criteria.inputs(context.workspace, context.record),
        )
        return None
    with ExitStack() as freeing:
        placed(context, freeing)
        red = checks_criteria.red(context.workspace, context.record, context.world.now)
        refused = checks_again.at_done(context, red, before)
    if refused is not None:
        raise refused
    digest = checks_criteria.digest(red.inputs)
    return PassRun(inputs=digest, outcome="passed", tip=red.inputs.tip)


def placed(context: frame.Context, freeing: ExitStack) -> None:
    """Wait at the gate for a place and hold it until `freeing` closes, only when the record's
    criteria name a test. Those are the tests `checks_criteria.red` runs, since
    `checks_plan.verified` gives the record's criteria or refuses before any test runs: a run
    with tests always holds a place, and a run with none waits for no place and takes none."""
    if not checks_red.tests_of(context.record.task.criteria.criteria):
        return
    gate = checks_gate.Gate(
        slug=context.record.task.slug,
        repo=context.workspace.checkout,
        teller=checks_tellers.Spoken(name="lem land polish"),
    )
    freeing.callback(gate.freed)
    gate.passed()
