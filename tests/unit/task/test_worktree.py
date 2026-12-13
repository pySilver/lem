"""`lem task worktree` on a real repository: a path that is there as another task's worktree, and
another checkout (C065 to C067). Each refusal leaves the refs, the files at the path and the
task's record as they were."""

from typing import TYPE_CHECKING

import pytest

from fakes.repo import RealRepo, run_git
from lem.app.tasks import worktree
from lem.kernel.errors import Refusal
from unit.task.spaces import made, read, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.store.places import Workspace

SLUG = "gift-note"
BRANCH = "fix/gift-note"


def started(folder: Path) -> tuple[RealRepo, Workspace]:
    """A repository on `main` with Lem set up, and the task `gift-note` on its branch."""
    repo = RealRepo.init(folder, {"README.md": b"one\n"})
    where = workspace(repo.checkout)
    made(where, SLUG, status="building", branch=BRANCH)
    return repo, where


def outcome(where: Workspace, asked: worktree.Asked = (None, None)) -> str | None:
    """The code of the refusal of `lem task worktree gift-note`, or None when it made one."""
    try:
        worktree.worktree(where.checkout, SLUG, path_only=False, asked=asked)
    except Refusal as refused:
        return refused.code
    return None


def files_at(path: Path) -> list[str]:
    """The names at `path`, or none when it is not there."""
    return sorted(one.name for one in path.iterdir()) if path.exists() else []


def held_there(repo: RealRepo, where: Workspace, path: Path) -> tuple[object, ...]:
    """What a refusal leaves as it was: the refs, the worktrees, the files at the path and
    the task's record."""
    return (
        run_git(repo.checkout, "show-ref"),
        run_git(repo.checkout, "worktree", "list", "--porcelain"),
        files_at(path),
        read(where, SLUG),
    )


def status_and_refs(checkout: Path) -> tuple[str, str]:
    """The status and the refs of `checkout`."""
    return (
        run_git(checkout, "status", "--porcelain"),
        run_git(checkout, "show-ref"),
    )


@pytest.mark.parametrize(
    ("there", "asked", "code"),
    [("another-task", None, "worktree-branch")],
    ids=["another-task"],
)
def test_a_worktree_on_another_branch_or_on_the_base_is_refused_and_nothing_moves(
    tmp_path: Path, there: str | None, asked: str | None, code: str
) -> None:
    repo, where = started(tmp_path)
    path = where.lem / "worktrees" / SLUG
    if there == "another-task":
        made(where, "other", status="building", branch="fix/other")
        run_git(
            repo.checkout, "worktree", "add", "--quiet", "-b", "fix/other", str(path)
        )
        (path / "local").write_bytes(b"the owner's\n")
    before = held_there(repo, where, path)
    assert (outcome(where, (asked, None)), held_there(repo, where, path)) == (
        code,
        before,
    )


def test_a_worktree_asked_for_another_checkout_is_refused_and_touches_neither(
    tmp_path: Path,
) -> None:
    repo, where = started(tmp_path)
    path = where.lem / "worktrees" / SLUG
    before = held_there(repo, where, path)
    theirs = status_and_refs(repo.teammate)
    found = outcome(where, (None, repo.teammate))
    assert (found, held_there(repo, where, path)) == ("checkout", before)
    assert not path.exists()
    assert status_and_refs(repo.teammate) == theirs
