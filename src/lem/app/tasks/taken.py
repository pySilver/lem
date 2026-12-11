"""A new task's branch that is taken already, refused before the task's record is written
(`project.taken_on_remote` on `main`): a branch an open task holds, one that origin has
(somebody's work, or a task of another machine), or a local branch that no open task holds (the
owner's own work, whose commits would go into the task's pull request).

The name is the one `--branch` gives, else TYPE/SLUG for every type a task takes, since the type
comes with the read, after the open. `seen` fetches origin before the claim lock and refuses
nothing; `refused` runs under the lock, on the records read there, so the task that holds the
branch is named also when origin has it. The open says so when the fetch did not run.
"""

from typing import TYPE_CHECKING

from lem.app.tasks import ports, remote
from lem.kernel.errors import Refusal
from lem.model.task import claim
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.records.record import Record
    from lem.records.task import Task
    from lem.store.places import Workspace

TYPES = ("feat", "fix", "docs", "refactor", "perf", "test", "chore", "question")
HEADS = "refs/heads/"
FIX = "add a word to the task's name, or give another --branch"
CODE = "branch-taken"


class Seen(Frozen, frozen=True, kw_only=True):
    """What the fetch before the lock saw: the new task's names origin has, or the line to
    say when the fetch did not run."""

    origin: tuple[str, ...] = ()
    said: str | None = None


def names(slug: str, branch: str | None) -> tuple[str, ...]:
    """The branches a new task may take."""
    if branch is not None:
        return (branch,)
    return tuple(f"{kind}/{slug}" for kind in TYPES)


def held(task: Task) -> tuple[str, ...]:
    """The branches an open task holds: the one its record names, else TYPE/SLUG of its type,
    else every TYPE/SLUG while it has no type."""
    if task.branch is not None:
        return (task.branch,)
    if task.shape is not None:
        kind = task.shape.type
        return (f"{kind}/{task.slug}",)
    return names(task.slug, None)


def seen(where: Workspace, slug: str, branch: str | None) -> Seen:
    """Fetch origin, and give the new task's names it has, or the line when it cannot."""
    git = ports.bound(where).git
    warning = remote.fetch_warning(git, where.checkout)
    if warning is not None:
        return Seen(
            said=f"{warning} Lem could not check whether origin has a branch for {slug}."
        )
    there = tuple(
        name for name in names(slug, branch) if git.remote_head(where.checkout, name)
    )
    return Seen(origin=there)


def refused(
    where: Workspace,
    asked: tuple[str, str | None],
    every: tuple[Record, ...],
    seen_before: Seen,
) -> None:
    """Under the claim lock, refuse a name of the new task (`asked`, its slug and `--branch`)
    that an open task holds, then one origin has (`seen_before`, the fetch's), then a local
    branch."""
    wanted = names(*asked)
    held_already(wanted, every)
    if seen_before.origin:
        raise origin_refusal(seen_before.origin[0], FIX)
    git = ports.bound(where).git
    local = [name for name in wanted if git.tip(where.checkout, HEADS + name)]
    if local:
        raise local_refusal(local[0], FIX)


def held_already(wanted: tuple[str, ...], every: tuple[Record, ...]) -> None:
    """Refuse the first of `wanted` that an open task of `every` holds, naming that task."""
    for record in every:
        task = record.task
        if task.status in claim.ENDED:
            continue
        both = [name for name in wanted if name in held(task)]
        if both:
            raise Refusal(
                CODE,
                f"{task.slug} holds {both[0]}: a task works on a branch of its own",
                FIX,
            )


def origin_refusal(branch: str, fix: str) -> Refusal:
    """The refusal of a new branch origin has, which no task here holds."""
    return Refusal(
        CODE,
        f"origin has the branch {branch} already, and no task here holds it: somebody's "
        "work, or a task of another machine",
        fix,
    )


def local_refusal(branch: str, fix: str) -> Refusal:
    """The refusal of a local branch no task here holds."""
    return Refusal(
        CODE,
        f"the local branch {branch} is there already, and no task here holds it: the "
        "owner's own work, whose commits would go into the task's pull request",
        fix,
    )
