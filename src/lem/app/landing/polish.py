"""`lem land polish`: the standard track's polish pass (`land.cmd_polish` on `main`;
`stages/polish.md`).

Its start takes the plan into the record as the checks do (`checks_take.taken`), so that a test
line the lead committed after the build's last `lem criteria record` reaches `--done` on record,
then keeps the tip it starts at and prints what its builder gets: the task's own commits,
the plan, the report and the defects outside the task it names, the backlog, the item the task
started from, and what the pass may not change. `--done`, after the builder, checks what it
committed: a worktree with changes nobody committed, a branch that no longer holds the start, a
change of a criterion's test or of the plan, and tests of the criteria that no longer pass on
the branch and fail on the base are each refused; a test that fails at the pass's start too is
the base's, named on the landing's record and refused `base-broke`, and its repair is no change
of the contract (`polish_done.py`). Then it keeps the pass, with its run of the criteria's
tests, which `checks` takes while that run's five inputs stay the same. A feature takes no
pass: each of its parts had its own.
"""

import copy
from functools import partial
from typing import TYPE_CHECKING

from lem.app.landing import (
    changes,
    checks_record,
    checks_take,
    polish_brief,
    polish_done,
    step,
)
from lem.model.landing import feature, polish
from lem.records.landing.start import Polished

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing import frame
    from lem.kernel.envelope import Envelope
    from lem.records.record import Record


def begun(record: Record, *, polished: Polished) -> Record:
    """The record with the pass started, and its span."""
    changed = changes.landing(record, polished=polished)
    return checks_record.begun(changed, name="polish", at=polished.at)


def started(context: frame.Context) -> polish_brief.Brief:
    """Start the pass at the tip, with the plan taken into the record first, or keep the start
    of one that is not done. The brief reads the record the take gave back."""
    record, world = context.record, context.world
    refused = polish.small(record) or feature.polish_refusal(record, world)
    if refused is not None:
        raise refused
    kept = record.landing.polished if record.landing else None
    if kept is not None:
        return polish_brief.brief_of(context, kept)
    held = copy.replace(context, record=checks_take.taken(context))
    kept = Polished(before=world.tip or "", at=world.now)
    held.write(held.record, partial(begun, polished=kept))
    return polish_brief.brief_of(held, kept)


def run(folder: Path, slug: str, *, done: bool) -> Envelope:
    """`lem land polish SLUG [--done]`."""
    act = polish_done.finished if done else started
    return step.landed(folder, slug, "polish", act)
