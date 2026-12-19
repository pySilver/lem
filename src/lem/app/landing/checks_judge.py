"""What the checks judge once their commands passed (`land.checks_body` on `main`), and the
criteria's check of the preflight before them (`checks_verdict.py`): that no command changed
the tree it judged, that each criterion's tests pass on the branch and fail on the base. A run
of them on record that passed is taken in place of a new one when it kept each test's branch
output and the criteria's digest and its five inputs are the same now (`checks_plan.can_take`),
whoever ran it: the polish pass, a builder's `lem criteria red`, an earlier run of the checks,
or this run's preflight, whose check stands as it was, fresh or taken. Only a changed input, or
a run of the release before, makes the two fresh worktrees of a new run (`checks_red_run.py`).
The size of the change is kept for the review; no code reads the bar, which the review judges
(`model/landing/bar.py`).
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.landing import (
    changes,
    checks_again,
    checks_criteria,
    checks_git,
    checks_plan,
    checks_ready,
    pr_owed,
)
from lem.kernel import clock
from lem.model.landing import checks, checks_ended
from lem.records.journal.criteria import CriteriaRun
from lem.records.landing.checks import ChangeSize, CriterionCheck

if TYPE_CHECKING:
    from lem.app.landing import frame
    from lem.kernel.errors import Refusal
    from lem.records.base import Moment
    from lem.records.red import Red

# A check of the criteria: its run, and the commit of the run on record it took, or None.
type Found = tuple[Red | None, str | None]


def tree_refusal(context: frame.Context, tip: str) -> Refusal | None:
    """A command that changed a tracked file, or made a commit, changed the tree it judged."""
    worktree, slug = context.worktree, context.record.task.slug
    changed = checks_git.changed(worktree)
    if changed:
        return checks_ended.tree_moved(slug, str(worktree), changed)
    moved = context.ports.git.tip(worktree, "HEAD") or tip
    if moved != tip:
        return checks_ended.committed(slug, str(worktree), tip, moved)
    return None


def taken(context: frame.Context) -> str | None:
    """The tip of the run of the criteria's tests on record that the checks take, when it
    passed and the criteria's digest and its five inputs are the same now; else None. A run of
    the release before, which kept no branch output, is not taken (`checks.unheard`): its
    tests run again, so that the review always reads what each printed on the branch."""
    record = context.record
    red = record.task.criteria.red
    if red is None or not red.ok or checks.unheard(red):
        return None
    now = checks_criteria.inputs(context.workspace, record)
    if not checks_plan.can_take(context.worktree, record, now):
        return None
    return red.inputs.tip


def size_of(context: frame.Context, base: str, tip: str) -> ChangeSize:
    """The change's size, in files and changed lines, for the pull request's line; whether the
    review reads it in parts is the brief's own rule (`review_brief.READ_AT`)."""
    stat = context.ports.git.diff_stat(context.worktree, base, tip)
    return ChangeSize(files=len(stat.paths), lines=stat.added + stat.removed)


def begun(context: frame.Context, at: str | None) -> None:
    """Write into the journal that the check of the criteria begins on the tip: its tests run,
    or the run on record at `at` is taken."""
    tip = context.world.tip or ""
    entry = CriteriaRun(at=clock.now(), tip=tip, taken=at)
    checks_ready.written(context, partial(changes.noted, entry=entry))


def criteria_run(
    context: frame.Context, now: Moment, early: Found | None = None
) -> Found:
    """The run of the criteria's tests that the checks take: the one on record, with its
    commit, when nothing it depends on changed; else a run of their own. Its start is on
    record first, and the open pull request's line after it (`pr_owed.told`). The check made
    before the commands (`early`) stands, fresh or taken, while its run is still the one on
    record and nothing it depends on changed."""
    at = taken(context)
    if (
        early is not None
        and at is not None
        and early[0] == context.record.task.criteria.red
    ):
        return early
    begun(context, at)
    if at is None:
        found = checks_criteria.red(context.workspace, context.record, now)
    else:
        found = context.record.task.criteria.red
    pr_owed.told(context)
    return found, at


def criteria_of(found: Red | None, taken: str | None) -> tuple[CriterionCheck, ...]:
    """Each criterion's test as the record keeps it: red on the base, green on the tip, and
    the commit of the run on record it was taken from."""
    if found is None:
        return ()
    return tuple(
        CriterionCheck(
            criterion=test.criterion,
            red_on_base=bool(test.on_base),
            green_on_tip=test.on_branch == 0,
            taken_at=taken,
        )
        for test in found.tests
    )


def criteria_refusal(context: frame.Context, found: Red | None) -> Refusal | None:
    """The run of the criteria that does not hold, in the words its check gives; after a
    polish pass and a rebase onto a new base, or a pass with no commit, a run whose red tests
    fail at the pass's end too refuses `base-broke`, with those tests on the landing's record
    (`checks_again.in_checks`)."""
    if found is None:
        return None
    return checks_again.in_checks(context, found)
