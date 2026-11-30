"""`lem task overlaps` on real git (`app/tasks/overlaps.py`): two other tasks' branches in a
throwaway repository whose local `main` lags origin's. The task whose branch changes a file of
the call is named with its lines; the one cut from origin's newer base, which changed another
file of the call, is not, since the base is origin's and not the local branch; a branch that is
no Lem task is never named (`docs/plans/2026-11-29-builder-told-of-other-tasks.md`, criteria 1
and 2)."""

from typing import TYPE_CHECKING

from fakes.command import lem
from fakes.repo import RealRepo, run_git, write
from unit.task.spaces import made, rows, workspace

if TYPE_CHECKING:
    from pathlib import Path

EXPORT = "shop/export.py"
REPORT = "shop/report.py"
INVOICE = "shop/invoice.py"
EXPORT_BODY = b"def columns():\n    name = 1\n    total = 2\n    return name, total\n"
FILES = {EXPORT: EXPORT_BODY, REPORT: b"report\n", INVOICE: b"invoice\n"}


def branch_with(
    repo: RealRepo, branch: str, start: str, files: dict[str, bytes]
) -> None:
    """A local `branch` cut from `start` in a worktree of its own, with one commit of `files`."""
    path = repo.checkout.parent / branch.replace("/", "-")
    run_git(repo.checkout, "worktree", "add", "--quiet", "-b", branch, str(path), start)
    write(path, dict(files))
    run_git(path, "add", "--all")
    run_git(path, "commit", "--quiet", "--message", f"change {', '.join(files)}")


def test_the_other_tasks_are_read_against_origins_base_while_the_local_base_lags(
    tmp_path: Path,
) -> None:
    repo = RealRepo.init(tmp_path / "repo", dict(FILES))
    gift = EXPORT_BODY.replace(b"total = 2\n", b"total = 2\n    gift = 3\n")
    branch_with(repo, "feat/gift-note", "origin/main", {EXPORT: gift})
    branch_with(repo, "feat/stray", "origin/main", {EXPORT: b"no task\n"})
    # origin's main moves on in `shop/report.py`; the local main stays where it was
    repo.outside_commit("main", {REPORT: b"report, moved on\n"})
    run_git(repo.checkout, "fetch", "--quiet", "origin")
    branch_with(repo, "feat/invoice-logo", "origin/main", {INVOICE: b"logo\n"})
    where = workspace(repo.checkout)
    made(where, "export-dates", status="building", branch="feat/export-dates")
    made(where, "gift-note", status="building", branch="feat/gift-note")
    made(where, "invoice-logo", status="planned", branch="feat/invoice-logo")
    ran = lem("task", "overlaps", "export-dates", EXPORT, REPORT, cwd=repo.checkout)
    assert ran.code == 0, ran
    lines = [{"first": 3, "last": 3, "function": "def columns():"}]
    assert rows(ran) == [
        {
            "slug": "gift-note",
            "status": "building",
            "branch": "feat/gift-note",
            "files": [{"path": EXPORT, "lines": lines}],
        }
    ]
