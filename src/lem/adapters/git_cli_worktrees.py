"""The worktrees git registers (`GitBranches.registered`, and the branch a linked worktree holds):
from `git worktree list --porcelain`, and each linked worktree's own folder in the repository's
git directory, whose name is the one it was added under, so that a worktree moved since is still
found.

A worktree whose folder is missing stays registered until `git worktree prune`, which this adapter
never runs: a worktree on a volume that is not mounted would lose its registration and its index.
"""

from pathlib import Path
from typing import TYPE_CHECKING

from lem.adapters.git_cli_stops import ABSOLUTE
from lem.ports.git_worktree import Registered

if TYPE_CHECKING:
    from lem.adapters.git_cli_shell import Shell

# One linked worktree: its path now, and the lines of its entry.
type Entry = tuple[Path, list[str]]
# The name each linked worktree was added under, by its path now.
type Names = dict[Path, str]
# The task's worktree path and its branch.
type Task = tuple[Path, str]

HEADS = "branch refs/heads/"
WORKTREE = "worktree "


def linked(shell: Shell, checkout: Path) -> list[Entry]:
    """Each linked worktree git registers, with the lines of its entry."""
    said = shell.said(checkout, "worktree", "list", "--porcelain")
    blocks = [block.splitlines() for block in said.split("\n\n")[1:]]
    return [
        (Path(lines[0].removeprefix(WORKTREE)).resolve(), lines)
        for lines in blocks
        if lines
    ]


def holds(shell: Shell, checkout: Path, branch: str) -> bool:
    """Whether a linked worktree holds `branch`."""
    head = f"{HEADS}{branch}"
    entries = linked(shell, checkout)
    return any(head in lines for _, lines in entries)


def registered(
    shell: Shell, checkout: Path, path: Path, branch: str
) -> Registered | None:
    """The linked worktree at `path`, added under its name, or holding `branch`."""
    common = Path(shell.said(checkout, "rev-parse", ABSOLUTE, "--git-common-dir"))
    names = admin_names(common)
    for where, lines in linked(shell, checkout):
        if ours(where, lines, names, (path, branch)):
            gone = missing(where, lines)
            return Registered(path=str(where), missing=gone)
    return None


def ours(where: Path, lines: list[str], names: Names, task: Task) -> bool:
    """Whether the entry at `where` is the task's: at its path, under its name, or holding
    its branch."""
    path, branch = task
    named = names.get(where) == path.name
    return where == path.resolve() or named or f"{HEADS}{branch}" in lines


def missing(where: Path, lines: list[str]) -> bool:
    """Whether the entry's folder is missing: git calls it prunable, or it is not there."""
    prunable = any(line.startswith("prunable") for line in lines)
    return prunable or not where.exists()


def admin_names(common: Path) -> dict[Path, str]:
    """The name each linked worktree was added under, by its path now."""
    found: dict[Path, str] = {}
    folder = common / "worktrees"
    if not folder.is_dir():
        return found
    for admin in folder.iterdir():
        gitdir = admin / "gitdir"
        if gitdir.is_file():
            named = Path(gitdir.read_text(encoding="utf-8").strip()).parent.resolve()
            found[named] = admin.name
    return found
