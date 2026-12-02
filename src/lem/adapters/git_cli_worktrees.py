"""The worktrees git registers (`GitBranches.registered`, and whether one holds a branch), from
`git worktree list --porcelain`, the main checkout among them.

A worktree whose folder is missing stays registered until `git worktree prune`, which this adapter
never runs: a worktree on a volume that is not mounted would lose its registration and its index.
"""

from pathlib import Path
from typing import TYPE_CHECKING

from lem.ports.git_worktree import Registered

if TYPE_CHECKING:
    from lem.adapters.git_cli_shell import Shell

# One worktree: its path, and the lines of its entry.
type Entry = tuple[Path, list[str]]

HEADS = "branch refs/heads/"
WORKTREE = "worktree "


def listed(shell: Shell, checkout: Path) -> list[Entry]:
    """Each worktree git registers, the main checkout first, with the lines of its entry."""
    said = shell.said(checkout, "worktree", "list", "--porcelain")
    blocks = [block.splitlines() for block in said.split("\n\n")]
    return [
        (Path(lines[0].removeprefix(WORKTREE)).resolve(), lines)
        for lines in blocks
        if lines
    ]


def holds(shell: Shell, checkout: Path, branch: str) -> bool:
    """Whether a worktree, the main checkout too, holds `branch`."""
    return registered(shell, checkout, None, branch) is not None


def registered(
    shell: Shell, checkout: Path, path: Path | None, branch: str
) -> Registered | None:
    """The worktree git registers at `path`, or any that holds `branch`."""
    head = f"{HEADS}{branch}"
    at = None if path is None else path.resolve()
    for where, lines in listed(shell, checkout):
        if where == at or head in lines:
            gone = missing(where, lines)
            return Registered(path=str(where), missing=gone)
    return None


def missing(where: Path, lines: list[str]) -> bool:
    """Whether the entry's folder is missing: git calls it prunable, or it is not there."""
    prunable = any(line.startswith("prunable") for line in lines)
    return prunable or not where.exists()
