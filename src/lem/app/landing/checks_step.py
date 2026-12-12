"""The step `lem land checks`, from its refusals before the first command to its record.

Before anything runs: a command to run, the criteria file taken into the record
(`checks_take.py`), the polish pass in the tip, and the gate (`checks_ready.py`); the rest
of the step goes on with the record the take wrote. Once those refusals passed, a fast task's
session gets the line `lem: SLUG early` before the gate, so that the early read and the draft
of the page start while the checks run (`checks_early.py`). Then, in the place of the machine
that the gate gave, with `LEM_LANDING` in the environment of its commands
(`checks_lender.marked`), which lets a wait of the run for the serial lock lend that place
(`checks_lend.py`), the preflight of the criteria and the bar, the commands, the serial ones
when the others passed, and the judgment with the check of the criteria (`checks_verdict.py`).
A term from `--stop` holds from the gate to the judgment (`checks_stop.py`): it ends what runs,
and the run is kept as stopped; once the run is judged the handler still holds, so that a term
changes nothing and the result is kept whole. A refusal of the run itself ends it as refused.
Each end is one `CheckEnd` in the journal, with the run on record and the checks' span ended;
after a pass, origin is read again first, so that its line names the step due on origin's base
as it is now (`checks_after.py`).
"""

import time
from contextlib import ExitStack
from functools import partial
from typing import TYPE_CHECKING

from lem.app.landing import (
    checks_after,
    checks_kept,
    checks_lender,
    checks_ready,
    checks_stop,
    checks_take,
    checks_verdict,
    step,
)
from lem.app.landing.checks_early import told_early
from lem.kernel import clock

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing import frame
    from lem.kernel.envelope import Envelope
    from lem.records.landing.checks import Checked


def act(context: frame.Context) -> Checked:
    """Run the checks on the tip, and record the run."""
    held = checks_take.ready(context)
    told_early(held)
    stopper = checks_stop.Stopper()
    with stopper.held():
        verdict = placed(held, stopper)
        checks_ready.written(held, checks_after.kept(held, verdict))
    if verdict.refusal is not None:
        raise verdict.refusal
    return verdict.run


def placed(held: frame.Context, stopper: checks_stop.Stopper) -> checks_verdict.Verdict:
    """Wait at the gate, then run and judge the checks in the place of the machine it gave,
    which goes back however the run ends; once judged, a term changes nothing."""
    with ExitStack() as freeing:
        freeing.callback(checks_ready.gated(held).freed)
        freeing.enter_context(checks_lender.marked(held.record.task.slug, held.run))
        began, ticked = clock.now(), time.monotonic()
        checks_ready.written(held, partial(checks_ready.began, at=began))
        verdict = checks_kept.timed(checks_verdict.judged(held, began), ticked)
        stopper.done = True
    return verdict


def run(folder: Path, slug: str) -> Envelope:
    """`lem land checks SLUG`."""
    return step.landed(folder, slug, "checks", act)
