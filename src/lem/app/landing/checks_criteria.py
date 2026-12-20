"""The check that each criterion's tests pass on the task's branch and fail on the base commit,
and the five inputs a run depends on (`criteria.cmd_red`, `cmd_inputs` and `inputs` on `main`).

A run that does not hold is written to the record and returned; a run that may not start, or
that was cut off, is refused, and what it started is ended and its worktrees removed first
(`checks_red_places.py`, `checks_red_run.py`). The settings are the main checkout's, so that a
branch cannot change what it is judged by. A test of a red run that fails on the branch may run
again at a commit before the tip (`again`), which tells a test the base broke from one the
polish pass or the change broke (`checks_again.py`); that run writes nothing of the record.

A git of the run that fails (`checks_red_run.GitFailed`) holds the task for the owner's step,
with its status kept, before the refusal goes on (`waits_for.stepped`):
the builder's `lem criteria red`, the polish pass and the landing's checks all run it here.
"""

from functools import partial
from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import (
    checks_git,
    checks_plan,
    checks_red_places,
    checks_red_run,
    checks_red_words,
)
from lem.app.tasks import bases, where
from lem.kernel import clock, errors, files
from lem.model.landing import checks, checks_red, waits_for
from lem.records.red import Failed, Inputs, Red, RedTest
from lem.settings.load import team_of
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing import checks_gate
    from lem.records.base import Moment
    from lem.records.holds import Blocked
    from lem.records.record import Record

CODE = "criteria"
# The owner's step after a git of the run failed.
GIT_STEP = "read git's words, put the repository right, then say go on"
type Tests = tuple[RedTest, ...]
# The folder of the task where a run of red tests again at another commit keeps what they
# printed, apart from the files of the run at the tip.
AGAIN = "again"


def worktree_of(workspace: places.Workspace, record: Record) -> Path:
    """The task's worktree; refused before it has one, or before its criteria are on record."""
    slug = record.task.slug
    worktree = where.worktree(workspace, slug)
    if not (worktree / ".git").exists():
        raise errors.Refusal(
            CODE,
            f"the task has no worktree at {worktree}",
            f"lem task worktree {slug} makes it",
        )
    if record.task.criteria.digest is None:
        raise errors.Refusal(
            CODE,
            f"{slug} has no criteria on record",
            f"lem criteria record {slug} reads them",
        )
    return worktree


def inputs(
    workspace: places.Workspace, record: Record, at: str | None = None
) -> Inputs:
    """The five inputs a run depends on, as they stand now: the tip (or the commit `at`), the
    base commit, the plan file, and the main checkout's `checks.setup` and `checks.serial`."""
    worktree = worktree_of(workspace, record)
    team = team_of(workspace.checkout)
    tip = at or checks_git.text(worktree, "rev-parse", "HEAD").strip()
    base = bases.bound(workspace, record)
    plan = record.task.plan
    return Inputs(
        tip=tip,
        base=checks_git.text(
            worktree,
            "merge-base",
            tip,
            checks_red_places.onto_of(workspace.checkout, base),
        ).strip(),
        plan=plan.path if plan else None,
        setup=team.checks.setup,
        serial=team.checks.serial,
    )


def digest(found: Inputs) -> str:
    """The digest of a run's five inputs, which tells a run of other inputs from this one."""
    return files.digest(msgspec.json.encode(found))


def checked(
    workspace: places.Workspace, record: Record, found: Inputs
) -> tuple[str, ...]:
    """Refuse a run that may not start (`checks_red.precondition`), and one whose test lines
    name a file that is not a file at the tip, one the branch renamed or deleted too
    (`checks_red_places.laid`): the landing calls it before the load gate, so that neither
    refusal waits for a place of the machine, nor is hidden by a red suite. Gives the files
    the run lays over the base."""
    worktree = worktree_of(workspace, record)
    base = bases.bound(workspace, record)
    onto = checks_red_places.onto_of(workspace.checkout, base)
    criteria = record.task.criteria.criteria
    refusal = checks_red.precondition(
        criteria,
        checks_git.changed(worktree),
        found,
        onto,
        fast=record.task.plan is None,
    )
    if refusal:
        raise refusal
    return checks_red_places.laid(worktree, found.tip, checks_red.tests_of(criteria))


def prepared(workspace: places.Workspace, record: Record) -> checks_red_run.Run:
    """What the run needs, once it may start: its inputs, its tests, and the files the branch
    changed, read before any test runs. The branch's change is `BASE..TIP`, as git names its
    files, since a worktree with changes nobody committed is already refused. The files laid
    over the base are those of the record's criteria (`checked`), which `verified` gives."""
    found = inputs(workspace, record)
    laid = checked(workspace, record, found)
    worktree = worktree_of(workspace, record)
    criteria = checks_plan.verified(worktree, record, found)
    tests = checks_red.tests_of(criteria.criteria)
    return checks_red_run.Run(
        checkout=workspace.checkout,
        folder=places.task_folder(workspace.state, record.task.slug),
        found=found,
        tests=tests,
        without=checks_red.without_of(criteria.criteria),
        digest=criteria.digest or "",
        laid=laid,
        kept=checks_red_words.kept_files(
            places.task_folder(workspace.state, record.task.slug), found.tip, tests
        ),
        changed=checks_git.listed(
            worktree, "diff", "--name-only", "--no-renames", "-z", found.base, found.tip
        ),
    )


def with_red(record: Record, *, made: Red, ran: Record, now: Moment) -> Record:
    """The record with this run as the newest of its criteria's check, and, for a run that did
    not hold, its tip and the moment `now` it is written as the newest failure, which a later
    run that holds keeps (`green_proof.fenced`); refused when the criteria changed while it ran
    (`ran` is the record it ran on)."""
    refused = checks.moved(ran.task.criteria, record.task.criteria)
    if refused is not None:
        raise refused
    failed = record.task.criteria.failed
    if not made.ok:
        failed = Failed(tip=made.inputs.tip, at=now)
    criteria = msgspec.structs.replace(record.task.criteria, red=made, failed=failed)
    task = msgspec.structs.replace(record.task, criteria=criteria)
    return msgspec.structs.replace(record, task=task)


def tested(
    workspace: places.Workspace,
    run: checks_red_run.Run,
    both: tuple[Path, Path],
    slug: str,
    gate: checks_gate.Gate | None,
) -> checks_red_run.Heard:
    """Run the tests of `run` on both sides in the worktrees `both`, removed after them
    however they end, and, with `gate`, in a place of the test runs and within the time limit
    of a test run (`checks_red_run.placed`); the caller holds the task's check lock."""
    if not run.tests:
        return checks_red_run.Heard(tests=(), setups=(), ends=())
    with (
        checks_red_places.kept(workspace.checkout, both, slug),
        checks_red_run.placed(gate) as ends,
    ):
        return msgspec.structs.replace(run, ends=ends).outcomes(both)


def red(
    workspace: places.Workspace,
    record: Record,
    now: Moment,
    gate: checks_gate.Gate | None = None,
) -> Red:
    """Run the criteria check and write it on the task's record, all under the task's check
    lock, which first removes what a dead run left: the tests, the removal of their worktrees,
    then `recorded`. A run with no test makes no worktree and takes no place; only the gate of
    `lem criteria red` gives one with tests a place and a time limit (`checks_red_run.placed`).
    A run stopped before its logs writes no file."""
    slug = record.task.slug
    run = prepared(workspace, record)
    with checks_red_places.locked(workspace, slug) as both:
        try:
            heard = tested(workspace, run, both, slug, gate)
        except checks_red_run.GitFailed as failure:
            raise held(workspace, slug, failure) from None
        made = run.red(now, heard.tests, heard.setups)
        recorded(workspace, record, heard, made)
    return made


def recorded(
    workspace: places.Workspace,
    record: Record,
    heard: checks_red_run.Heard,
    made: Red,
) -> None:
    """Write the files of `heard`, then `made` on the task's record as a pure change, then
    prune the files of `red/` it does not name. A refusal, which comes before the record's
    write (`record-form`, `newer-release`, `contract-moved`, `ended`), removes each file this
    run made new and no other; any other end keeps them, as no record names them or the one
    just written does, and the next run whose record goes through prunes those it does not."""
    slug = record.task.slug
    folder = places.task_folder(workspace.state, slug)
    new: list[Path] = []
    with checks_red_words.undone(new):
        # `extend` appends each file as it is made: a refusal leaves those before it.
        new.extend(heard.written(folder))
        tasks.applied(
            workspace.state,
            slug,
            lambda before: with_red(before, made=made, ran=record, now=clock.now()),
        )
    checks_red_words.pruned(folder, made.tests)


def held(
    workspace: places.Workspace, slug: str, failure: checks_red_run.GitFailed
) -> checks_red_run.GitFailed:
    """Hold the task for the owner's step after a git of the run failed, with its status kept,
    and give the refusal again with the hold's fix, which names his go on; a task that another
    hold keeps already stays as it is, and its refusal keeps the fix it had."""
    state, now = workspace.state, clock.now()
    change = partial(waits_for.stepped, why=failure.why, fix=GIT_STEP, now=now)
    written = tasks.applied(state, slug, change)
    return refusal_of(failure, waits_for.step_of(written.task))


def refusal_of(
    failure: checks_red_run.GitFailed, hold: Blocked | None
) -> checks_red_run.GitFailed:
    """The refusal of a git of the run that failed, with the fix of the task's hold of the
    owner's step `hold`, or its own with none."""
    fix = failure.fix if hold is None else hold.fix
    return checks_red_run.GitFailed(failure.code, failure.why, fix)


def again(
    workspace: places.Workspace, record: Record, tests: Tests, reference: str
) -> Tests:
    """Run setup and `tests` on `reference` in a fresh worktree. Only `on_branch` there tells
    whether the base broke a test. Keep failures under `again/` and leave the tip's record and
    evidence for the review.
    """
    run = again_run(workspace, record, tests, reference)
    with checks_red_places.ready(workspace, record.task.slug) as both:
        side = run.side(checks_red_run.BRANCH, both, [])
        side.keep()
    return tuple(
        RedTest(
            criterion=test.criterion,
            command=test.command,
            files=test.files,
            on_branch=code,
        )
        for test, code in zip(tests, side.codes, strict=True)
    )


def again_run(
    workspace: places.Workspace, record: Record, tests: Tests, reference: str
) -> checks_red_run.Run:
    """What the run of `tests` again at `reference` needs: its inputs at that commit, and the
    files under `again/` of the task's folder that keep what a test printed when it failed."""
    folder = places.task_folder(workspace.state, record.task.slug) / AGAIN
    return checks_red_run.Run(
        checkout=workspace.checkout,
        folder=folder,
        found=inputs(workspace, record, reference),
        tests=tests,
        without=(),
        digest="",
        laid=(),
        changed=(),
        kept=checks_red_words.kept_files(folder, reference, tests),
    )
