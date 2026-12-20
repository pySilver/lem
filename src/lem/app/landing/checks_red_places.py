"""Where a check of the criteria runs, and the facts of git it starts from: its two worktrees
beside the task's own, the lock that lets one check of a task run at a time, a stop of the run,
the base it is measured against, and the files it lays over the base (`criteria.remove`,
`onto_of` and `cmd_red` on `main`).

The worktrees of the check are `SLUG.red-tip` and `SLUG.red-base` beside the task's worktree,
and no other: a worktree of the developer's under the same prefix stays. Each is removed before
the run, whatever a dead run left, and after it, however it ended. The lock is the kernel's, so
it goes with its process: whoever holds it knows that a worktree it finds is a dead run's.
Each goes by its own `git worktree remove`, which drops its own entry. No `git worktree prune`
runs: it acts on every worktree of the repository and drops the entry and the index of one on a
volume that is not mounted (`adapters/git_cli_worktrees.py`).
"""

import os
import shutil
from contextlib import contextmanager
from typing import TYPE_CHECKING

from lem.app.landing import checks_git, checks_red_run
from lem.app.tasks import where
from lem.kernel import errors, locks
from lem.model.landing import checks_ended
from lem.store import places

if TYPE_CHECKING:
    from collections.abc import Generator, Iterable, Sequence
    from pathlib import Path

    from lem.records.red import RedTest

LOCK = "red.lock"
CODE = "criteria"
BLOB = "blob"
WORKTREE = "worktree"
STOPPED = "the check was stopped, and its commands are ended"
REMOVED = "its worktrees are removed"
JOIN = "; "


def onto_of(checkout: Path, base: str) -> str:
    """What the branch is measured against: origin's base branch, or the base branch itself in
    a repository with no origin."""
    remotes = checks_git.text(checkout, "remote").split()
    return f"origin/{base}" if "origin" in remotes else base


def laid(worktree: Path, tip: str, tests: Sequence[RedTest]) -> tuple[str, ...]:
    """The files laid over the base, each file a test names; one that is a folder or no file
    on the branch is refused, since a folder would lay the change itself over the base."""
    named = [(test.criterion, name) for test in tests for name in test.files]
    for number, name in named:
        kind = checks_git.kind_at(worktree, tip, name)
        if kind != BLOB:
            kind = "a folder" if kind == "tree" else "not a file"
            raise errors.Refusal(
                CODE,
                f"criterion {number}: {name!r} is {kind} on the branch",
                "name each file that holds the test, one by one and relative to the root: a "
                "folder would lay the change itself over the base commit",
            )
    return tuple(sorted({each for _, each in named}))


def removed(checkout: Path, found: Iterable[Path]) -> tuple[str, ...]:
    """Remove each worktree of the check, a locked one too, and say each that stays. An entry
    still listed once its folder is gone takes one more `remove`: git refuses a folder with no
    `.git` file, and drops the entry of one that is gone."""
    gone = sorted(found)
    for doomed in gone:
        checks_git.raw(checkout, WORKTREE, "unlock", str(doomed))
        dropped(checkout, doomed)
        shutil.rmtree(doomed, ignore_errors=True)
    left = stays(checkout, gone)
    for doomed in left:
        dropped(checkout, doomed)
    if left:
        left = stays(checkout, left)
    return tuple(checks_ended.stuck(path, checkout) for path in left)


def dropped(checkout: Path, doomed: Path) -> None:
    """`git worktree remove` of one worktree, which drops its own entry and no other. Twice
    `--force`: a worktree with changes, and one that a command locked."""
    checks_git.raw(checkout, WORKTREE, "remove", "--force", "--force", str(doomed))


def stays(checkout: Path, gone: Sequence[Path]) -> list[Path]:
    """Each of `gone` that git still lists or whose folder is still there; each of them when
    git cannot list its worktrees."""
    ran = checks_git.raw(checkout, WORKTREE, "list", "--porcelain", "-z")
    if ran.returncode:
        return list(gone)
    listed = {
        os.fsdecode(entry).removeprefix("worktree ")
        for entry in ran.stdout.split(b"\0")
    }
    return [path for path in gone if str(path) in listed or path.exists()]


@contextmanager
def cleaned(
    checkout: Path, found: tuple[Path, Path], stuck: list[str]
) -> Generator[None]:
    """Remove both worktrees once, however the run ends, and say in `stuck` each that stays."""
    try:
        yield
    finally:
        stuck.extend(removed(checkout, found))


@contextmanager
def kept(checkout: Path, found: tuple[Path, Path], slug: str) -> Generator[None]:
    """Remove both worktrees however the run ends. A worktree that stays is said whatever else
    went wrong: the first failure does not hide it, and keeps its mark (`checks_red_run.remade`).
    A stop passes on as a stop."""
    stuck: list[str] = []
    try:
        with cleaned(checkout, found, stuck):
            yield
    except errors.Refusal as failure:
        left = JOIN.join(stuck) or REMOVED
        raise checks_red_run.remade(failure, f"{failure.why}; {left}") from None
    if stuck:
        again = f"lem criteria red {slug} runs the check again"
        raise errors.Refusal(CODE, JOIN.join(stuck), again)


@contextmanager
def ready(workspace: places.Workspace, slug: str) -> Generator[tuple[Path, Path]]:
    """Hold the task's check lock, remove what a dead run left, and give the two worktrees'
    places, the branch's first, which `kept` removes after the run, before the lock goes."""
    with locked(workspace, slug) as found, kept(workspace.checkout, found, slug):
        yield found


@contextmanager
def locked(workspace: places.Workspace, slug: str) -> Generator[tuple[Path, Path]]:
    """Hold the task's check lock, remove what a dead run left, and give the two worktrees'
    places, the branch's first: a run holds it over its tests, the removal of its worktrees
    (`kept`), its files, its record and their prune, so that no other run of the task
    removes or writes any of them meanwhile."""
    parent = where.worktree(workspace, slug).parent
    found = (parent / f"{slug}.red-tip", parent / f"{slug}.red-base")
    with locks.tried(places.task_folder(workspace.state, slug) / LOCK) as stream:
        if stream is None:
            raise errors.Refusal(
                CODE,
                "another check of this task's criteria runs now",
                f"wait for it to end, then run lem criteria red {slug} again",
            )
        stuck = removed(workspace.checkout, found)
        if stuck:
            raise errors.Refusal(
                CODE, JOIN.join(stuck), f"lem criteria red {slug} runs it again"
            )
        yield found


@contextmanager
def stopped(slug: str) -> Generator[None]:
    """A stop of `lem criteria red` while it is held is refused in the words of a stop: by
    then what it started is ended, and its worktrees are removed (`kept`, which lets the stop
    pass, so that the checks keep a stop of their own as stopped)."""
    try:
        yield
    except InterruptedError:
        again = f"lem criteria red {slug} runs the check again"
        raise errors.Refusal(CODE, f"{STOPPED}; {REMOVED}", again) from None
