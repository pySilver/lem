"""The `Git` port's go-on of a stopped rebase, a part of `GitRewrite`:
what Lem reads and does at a stop of `base`'s rebase whose files are all built files, once their
commands wrote them (`app/landing/base_rebuild.py`)."""

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.git_facts import Conflict, GitRefused, Pending
    from lem.records.base import Sha


class GitResolve(Protocol):
    """Read `Pending` even outside a rebase so a start again can name what removal loses. Stage the
    named paths and continue without an editor or recorded resolutions. Give the new tip, each
    unmerged file at the next stop, or the refusal when a hook stops git with no conflict.
    """

    def pending(self, where: Path) -> Pending: ...
    def stage(self, worktree: Path, paths: tuple[str, ...]) -> None: ...
    def go_on(self, worktree: Path) -> Sha | Conflict | GitRefused: ...
