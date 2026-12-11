"""The branch a task's worktree is cut on, and the branch one that is there is on
(`project.cmd_worktree` on `main`).

A branch that the task's record names and the main checkout has already (a task whose worktree was
removed) is taken as it is, with no fetch. Any other is cut from origin's base after a fetch;
without a fetch, from the local base as it is now, which the command says. That cut makes the
branch with git's create-only step, so a local head of that name, made even during the fetch, is
refused and kept: the owner's own work (`taken.py`). A worktree that is there must be on the task's
branch: the landing reads the branch its HEAD names.
"""

from typing import TYPE_CHECKING

from lem.app.tasks import remote, taken
from lem.kernel.errors import Refusal
from lem.ports.git_facts import GitRefused

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.wiring import Ports

HEADS = "refs/heads/"
# A branch to cut, and the start it is cut from.
type Todo = tuple[str, str]
CUT_FIX = "give the task another branch: lem task worktree SLUG --branch NAME"


def text(path: Path) -> str:
    """A file git keeps, stripped; empty when it does not read."""
    try:
        return path.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def branch_on(worktree: Path) -> str | None:
    """The branch the worktree's HEAD names, read from the files git keeps; None when it is
    detached or does not read."""
    named = text(worktree / ".git").removeprefix("gitdir:").strip()
    if not named:
        return None
    ref = text(worktree / named / "HEAD").removeprefix("ref:").strip()
    return ref.removeprefix(HEADS) if ref.startswith(HEADS) else None


def on_branch(worktree: Path, branch: str) -> None:
    """Refuse a worktree that is there on another branch than the task's."""
    found = branch_on(worktree)
    if found == branch:
        return
    on = found or "no branch"
    raise Refusal(
        "worktree-branch",
        f"{worktree} is a worktree on {on}, not on {branch}: the task's worktree is the one "
        "on its branch",
        f"check it out on {branch}, or give --branch {on}",
    )


def taken_refusal(branch: str) -> Refusal:
    """The refusal of a new branch origin has, which no task here holds."""
    return taken.origin_refusal(
        branch,
        "a task takes a branch of its own: add a word to the slug, or give another --branch",
    )


def fetched(given: Ports, checkout: Path, start: str) -> tuple[str, str | None]:
    """Fetch origin, or give the local base and the reason."""
    warning = remote.fetch_warning(given.git, checkout)
    if warning is not None:
        local = start.removeprefix("origin/")
        return (
            local,
            f"{warning} The branch starts from {local} in the local repository.",
        )
    return start, None


def cut(
    given: Ports, checkout: Path, path: Path, todo: Todo, *, recorded: bool
) -> str | None:
    """Add the worktree at `path` on the branch `todo` names: its head as it is when the task's
    record names it (`recorded`), else a new branch cut from its start (origin's base unless
    asked), which git refuses over a head that is there; give the line to say when the fetch
    did not run or failed."""
    branch, start = todo
    if recorded and given.git.tip(checkout, HEADS + branch) is not None:
        given.git.worktree_add(checkout, path, branch, None)
        return None
    start, said = fetched(given, checkout, start)
    if said is None and given.git.remote_head(checkout, branch) is not None:
        raise taken_refusal(branch)
    if isinstance(given.git.worktree_add(checkout, path, branch, start), GitRefused):
        raise taken.local_refusal(branch, CUT_FIX)
    return said


def fresh(given: Ports, checkout: Path, todo: Todo, *, origin_answered: bool) -> None:
    """Reserve a resume's own branch with Git's create-only operation."""
    branch, start = todo
    if origin_answered and given.git.remote_head(checkout, branch) is not None:
        raise taken_refusal(branch)
    made = given.git.branch_add(checkout, branch, start)
    if isinstance(made, GitRefused):
        error = made.said
        raise Refusal(
            "branch-taken",
            f"git could not make the resume's branch {branch} from {start}: {error}",
            "correct the Git error for that branch, then run the resume again",
        )
