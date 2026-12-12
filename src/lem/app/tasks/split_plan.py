"""The plan of the whole on a feature's branch (`lem task split`;
`docs/plans/2026-12-09-lem-proposes-the-split.md`, task 1): a feature asked as "plan only" splits
at the owner's build of the plan he read, and each part reads that plan in its base, so its
commits go from the branch the lead committed it on onto `feature/NAME`, cut from origin's
base. A feature with no plan on record needs nothing of this.
"""

import shlex
from typing import TYPE_CHECKING

from lem.app.tasks import ports
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record
    from lem.store.places import Workspace

# The branch a refusal names when the record does not say which one the plan is on.
UNNAMED = "BRANCH"


def commands(path: Path, plan: str, on: str, base: str) -> str:
    """The commands that take the commits of the plan `plan` from the branch `on` onto the
    branch the worktree `path` is on."""
    where = shlex.quote(str(path))
    listed = f"git -C {where} log --reverse --format=%H origin/{base}..{on} -- {plan}"
    return (
        f"git -C {where} cherry-pick each commit of the plan {plan} in their order, as "
        f"{listed} lists them"
    )


def switch_of(path: Path, branch: str, base: str) -> str:
    """The command that puts the worktree `path` on `branch`, cut from origin's `base`."""
    where = shlex.quote(str(path))
    return f"git -C {where} switch --create {branch} origin/{base}"


def switched(path: Path, record: Record, branches: tuple[str, str, str]) -> str:
    """The commands that put the worktree `path`, on the branch `on`, on the feature's
    branch cut from origin's base, of `branches` in that order, and take the plan on record
    there."""
    on, branch, base = branches
    switch = switch_of(path, branch, base)
    if record.task.plan is None:
        return switch
    taken = commands(path, record.task.plan.path, on, base)
    return f"{switch}, {taken}"


def committed_on(record: Record, feature: str) -> str:
    """The branch the plan on record was committed on, as the record names the task's
    branch, or a word in its place when it names none or the feature's own."""
    on = record.task.branch
    return UNNAMED if on is None or on == feature else on


def picks(path: Path, plan: str, on: str, base: str) -> str:
    """The commands of `commands`, and what the word in place of the branch `on` stands for
    when the record names none."""
    fix = commands(path, plan, on, base)
    if on != UNNAMED:
        return fix
    return f"{fix}, {UNNAMED} the branch the plan was committed on"


def holds_plan(where: Workspace, record: Record, path: Path) -> bool:
    """Whether the worktree `path` holds the plan on record at its HEAD, or none is."""
    plan = record.task.plan
    if plan is None:
        return True
    return ports.bound(where).git.show(path, "HEAD", plan.path) is not None


def held(where: Workspace, record: Record, path: Path, branch: tuple[str, str]) -> None:
    """Refuse the feature with its plan on record whose branch, `feature/NAME` of `branch`
    with origin's base after it, in the worktree `path`, does not hold that plan."""
    plan = record.task.plan
    if plan is None or holds_plan(where, record, path):
        return
    feature, base = branch
    fix = picks(path, plan.path, committed_on(record, feature), base)
    slug = record.task.slug
    raise Refusal(
        "split-plan",
        f"{feature} holds no {plan.path}, the plan of the whole that each part reads in "
        "its base",
        f"{fix}, and run lem task split {slug} again",
    )
