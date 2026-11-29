"""The `Git` port's facts of paths (the design's part 4): the files of a folder at a commit, the
paths a range changed and the lines it changed in one of them, the commits of a branch that a
base holds already by their patch, and what a merge commit changed beside git's own merge of its
parents; and the tip of every local branch, which the board server's watch reads in one call
each tick.

The names are filesystem paths, ready for another call that names a file.
"""

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.git_facts import Commit, Lines
    from lem.records.base import Sha


class GitChanges(Protocol):
    """The files under `folder` at `rev` (`git ls-tree`), the paths that differ between two
    commits with no rename folded (`git diff --name-only --no-renames -z`), the lines of the
    older commit that each hunk of one path's diff with no context changes (`git diff -U0`),
    and the commits of `tip` that `onto` lacks but whose patch it holds (`git log
    --cherry-mark`), which a rebase onto it leaves out; and the diff of a merge commit against
    git's own merge of its parents (`git show --remerge-diff`), empty for a merge git made
    alone, whose form "is subject to change" (git-show, 2026-11-27); the commit a merge in
    progress takes in (`MERGE_HEAD`), None while no merge is in progress; and the tip of every
    branch under `refs/heads`, by its name after that prefix (`git for-each-ref refs/heads`)."""

    def files(self, where: Path, rev: str, folder: str) -> tuple[str, ...]: ...
    def changed_paths(self, where: Path, since: str, until: str) -> tuple[str, ...]: ...
    def changed_lines(
        self, where: Path, since: str, until: str, path: str
    ) -> tuple[Lines, ...]: ...
    def left_out(self, where: Path, onto: str, tip: str) -> tuple[Commit, ...]: ...
    def remerge(self, where: Path, commit: str) -> str: ...
    def merge_head(self, where: Path) -> Sha | None: ...
    def heads(self, where: Path) -> dict[str, Sha]: ...
