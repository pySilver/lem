"""A red run of the criteria judged by kind: its tests that fail on the branch run again at a commit
before the tip, and those red there too are named as broken by the base, on the landing's
record, in one write (task 2 of `docs/plans/2026-12-11-base-broken-criteria-tests-get-repaired.md`).

At `lem land polish --done` the commit is the pass's start (`Polished.before`), and the refusal
is `polish.judged`'s. In the checks it is the pass's end (`base_broken.reference`), only after a
rebase that moved the branch onto a new base after the pass, or after a pass with no commit;
when that commit is the tip itself, the run at the tip is the run at it, and no second run is
made. The run again writes nothing of the criteria's record (`checks_criteria.again`).
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.landing import checks_criteria, checks_ready
from lem.kernel import clock
from lem.model.landing import base_broken, checks_red, polish

if TYPE_CHECKING:
    from lem.app.landing import frame
    from lem.kernel.errors import Refusal
    from lem.records.base import Sha
    from lem.records.red import Red, RedTest


def again(context: frame.Context, red: Red, reference: Sha) -> tuple[RedTest, ...]:
    """The tests of `red` that fail on the branch, each with its exit at `reference`: run there
    again, or, when `reference` is the run's own tip, as the run gave them."""
    tests = base_broken.failing(red)
    if not tests or reference == red.inputs.tip:
        return tests
    return checks_criteria.again(context.workspace, context.record, tests, reference)


def named(context: frame.Context, found: polish.Judged) -> Refusal | None:
    """Write the tests `found` names as broken by the base on the landing's list, in one write
    of the record as it is now, and give the run's refusal."""
    if found.named:
        checks_ready.written(context, partial(base_broken.listed, named=found.named))
    return found.refusal


def at_done(context: frame.Context, red: Red, before: Sha) -> Refusal | None:
    """The refusal of the run of `lem land polish --done`, with its red tests run again at
    `before`, the pass's start: `unheld` with a test of the pass, the check's own with a test
    whose proof failed, `base-broke` when the base broke each; None when the run holds."""
    if checks_red.failed(red) is None:
        return None
    found = polish.judged(
        red, again(context, red, before), reference=before, at=clock.now()
    )
    return named(context, found)


def in_checks(context: frame.Context, red: Red) -> Refusal | None:
    """The refusal of the checks' run of the criteria: today's (`checks_red.failed`), except
    after a polish pass that the rule of `base_broken.reference` names, where a run whose red
    tests the base broke refuses `base-broke`; None when the run holds."""
    refusal = checks_red.failed(red)
    reference = base_broken.reference(context.record)
    if refusal is None or reference is None:
        return refusal
    found = base_broken.judged(
        red, again(context, red, reference), reference=reference, at=clock.now()
    )
    return named(context, found)
