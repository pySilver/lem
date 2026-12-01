"""The criteria file taken into the task's record before the checks' first command, and at the
start of the polish pass, which comes before the checks on the standard track.

The file is the one `lem criteria record` reads: the plan the record names, else the task's
plan, else `criteria.md` of a fast-track task. It is read and refused as that command reads and
refuses it, so a criterion reworded with no record of the change is refused with
`criteria-differ`, and it is written only when it differs from the record, with that command's
Activity line. So a test line a repair builder or a lead changed is the one the whole run uses,
with no `lem criteria record` by anyone. The one refusal of that command the take leaves out, a
test line that names a file the branch changed whose path is not a test's, comes in the checks
right after it, still before the load gate (`checks_criteria.checked`).

The take comes before the load gate, which may hold a run for many minutes, so that the refusal
of new words comes within seconds. The step goes on with the record the take wrote: the mark of
the contract, the run's mark of the criteria and the reread after the commands
(`checks_verdict.Judgment.reread`) all start from it, and no run is thrown away as
`contract-moved` for the step's own write. A refusal of the take is the run's refused end before
its first command, written as a refusal of the run itself is; an approved task whose recheck the
take refuses with `criteria-differ` leaves the merge line as a red run does
(`model/landing/merge_recheck.py`), and the take's other refusals do not.
"""

import dataclasses
from functools import partial
from typing import TYPE_CHECKING

from lem.app.criteria import show, where
from lem.app.landing import checks_kept, checks_ready, checks_verdict
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.criteria import contract

if TYPE_CHECKING:
    from lem.app.landing import frame
    from lem.records.base import Moment
    from lem.records.record import Record
    from lem.store import tasks


def taken(context: frame.Context) -> Record:
    """The task's record with the criteria file taken into it, written only when the file
    differs from the record."""
    here = where.Here(workspace=context.workspace, slug=context.record.task.slug)
    return show.taken(here, context.record)


def refused_before(
    context: frame.Context, refusal: Refusal, at: Moment
) -> tasks.Change:
    """The write of a run refused before its first command, as a refusal of the run itself is
    written: the run with what it found so far, and its end."""
    mark = contract.mark(context.record.task)
    judgment = checks_verdict.Judgment(
        context=context, began=at, contract=mark, started=context
    )
    verdict = dataclasses.replace(judgment.refused(refusal, refusal.why), contract=mark)
    return partial(checks_kept.kept, world=context.world, verdict=verdict, at=at)


def ready(context: frame.Context) -> frame.Context:
    """Refuse a run that may not start, with the criteria file taken into the record after the
    refusal of a run with no command; the context the step goes on with holds the record the
    take gave back."""
    checks_ready.decided(context)
    try:
        record = taken(context)
    except Refusal as refusal:
        checks_ready.written(context, refused_before(context, refusal, clock.now()))
        raise
    held = dataclasses.replace(context, record=record)
    checks_ready.ready(held)
    return held
