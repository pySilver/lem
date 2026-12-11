"""The board's reads of the folder of the task a page opens: its documents, never the files of a
whole checkout that an agent cloned into it.

The task new-suite-from-the-merged-list held such a clone, `main-tip/` with its `.git`, `.venv`
and `node_modules` (27,178 files of the folder's 27,330, 2026-12-12), and its panel took 6 to 22 s
to open on the owner's board against 0.6 s for the other blocked task: each draw listed every file
of the clone (`folder.listed`), and each request and each half-second tick of an open panel's
stream stated every one of them for the task's stamp (`watched.task_files`)."""

from typing import TYPE_CHECKING

from lem.board import watched
from lem.board.views import folder

if TYPE_CHECKING:
    from pathlib import Path

SLUG = "gift-note"
CLONE = "main-tip"


def task_folder(state: Path) -> Path:
    """A task folder with two documents of its own and a clone of the repository beside them."""
    where = state / "tasks" / SLUG
    for name in (
        "handoff.md",
        "red/criterion-1-base.log",
        f"{CLONE}/.git/HEAD",
        f"{CLONE}/README.md",
        f"{CLONE}/src/shop/export.py",
        f"{CLONE}/node_modules/eslint/package.json",
        f"{CLONE}/.venv/bin/python",
    ):
        path = where / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("x")
    return where


def test_the_files_of_a_clone_in_the_task_folder_are_not_listed(tmp_path: Path) -> None:
    where = task_folder(tmp_path)
    paths = [stat.path for stat in folder.listed(where)]
    assert [path for path in paths if path.startswith(f"{CLONE}/")] == []
    assert "handoff.md" in paths


def test_the_files_of_a_clone_in_the_task_folder_are_not_stamped(
    tmp_path: Path,
) -> None:
    where = task_folder(tmp_path)
    paths = [
        path.relative_to(where).as_posix()
        for path in watched.task_files(tmp_path, SLUG)
    ]
    assert [path for path in paths if path.startswith(f"{CLONE}/")] == []
    assert "handoff.md" in paths
