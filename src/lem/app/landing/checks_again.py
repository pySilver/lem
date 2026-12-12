"""A red run of the criteria judged by kind: its tests that fail on the branch run again at a commit
before the tip, and those red there too are named as broken by the base, on the landing's
record, in one write (task 2 of `docs/plans/2026-12-11-base-broken-criteria-tests-get-repaired.md`).

At `lem land polish --done` the commit is the pass's start (`Polished.before`), and the refusal
is `polish.judged`'s. In the checks it is the pass's end (`base_broken.reference`), only after a
rebase or a builder's resolution of a conflict that moved the branch onto a new base after the
pass, or after a pass with no commit; when that commit is the tip itself, the run at the tip is
the run at it, and no second run is made. Only a test that is there at that commit runs again (`held`). The run again writes nothing
of the criteria's record (`checks_criteria.again`).
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.landing import checks_criteria, checks_ready
from lem.kernel import clock
from lem.model.landing import base_broken, checks_red, polish, polish_plan

if TYPE_CHECKING:
    from lem.app.landing import frame
    from lem.kernel.errors import Refusal
    from lem.records.base import Sha
    from lem.records.criterion import Criterion, CriterionTest
    from lem.records.red import Red, RedTest


def again(context: frame.Context, red: Red, reference: Sha) -> tuple[RedTest, ...]:
    """The tests of `red` that fail on the branch, each with its exit at `reference`: run there
    again, or, when `reference` is the run's own tip, as the run gave them. A test that is not
    there (`held`) does not run again, and keeps the refusal it had before the run again."""
    tests = base_broken.failing(red)
    if not tests or reference == red.inputs.tip:
        return tests
    there = held(context, tests, reference)
    if not there:
        return ()
    return checks_criteria.again(context.workspace, context.record, there, reference)


def held(
    context: frame.Context, tests: tuple[RedTest, ...], reference: Sha
) -> tuple[RedTest, ...]:
    """The tests of `tests` that are there at `reference`: the plan's text there holds the
    line of each (`base_broken.line_at`), and each file of that line is a file there. A test
    the change added after `reference` fails there because it is not there, which says
    nothing of the base."""
    criteria = criteria_at(context, reference)
    if criteria is None:
        return ()
    return tuple(
        test
        for test in tests
        if laid(context, base_broken.line_at(test, criteria), reference)
    )


def criteria_at(context: frame.Context, reference: Sha) -> tuple[Criterion, ...] | None:
    """The criteria of the plan's text at `reference`; None when no reader can read them."""
    plan = context.record.task.plan
    if plan is None:
        return None
    text = plan_at(context, reference, plan.path)
    return None if text is None else polish_plan.read(text, plan.path)


def laid(context: frame.Context, line: CriterionTest | None, reference: Sha) -> bool:
    """Whether the plan's `line` is there at `reference` with each of its files."""
    if line is None:
        return False
    return all(present(context, reference, path) for path in line.files)


def present(context: frame.Context, reference: Sha, path: str) -> bool:
    """Whether `path` is a file at `reference`."""
    return context.ports.git.show(context.worktree, reference, path) is not None


def plan_at(context: frame.Context, rev: Sha, path: str) -> str | None:
    """The plan's text at the commit `rev`; None when it is no file there, or no UTF-8."""
    raw = context.ports.git.show(context.worktree, rev, path)
    if raw is None:
        return None
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return None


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
