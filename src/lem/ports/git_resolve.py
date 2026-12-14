"""The `Git` port's go-on of a stopped rebase (the design's part 4), a part of `GitRewrite`:
what Lem reads and does at a stop of `base`'s rebase whose files are all built files, once their
commands wrote them (`app/landing/base_rebuild.py`)."""

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.git_facts import Conflict, GitRefused, Pending
    from lem.records.base import Sha


class GitResolve(Protocol):
    """What the worktree holds that its commit does not (`Pending`), a fact that changes
    nothing and that reads any worktree, also one with no rebase (a start again names its
    `paths` before it removes the worktree); the stage of the paths named (`git add --all`);
    and the go-on of the rebase with no editor, which gives the new tip, the files of the next
    stop, or git's refusal of a go-on that stopped with no file in conflict (a hook). The go-on
    runs with git's recorded resolutions off, as the rebase does, so that the files of a stop
    are each file git leaves unmerged."""

    def pending(self, where: Path) -> Pending: ...
    def stage(self, worktree: Path, paths: tuple[str, ...]) -> None: ...
    def go_on(self, worktree: Path) -> Sha | Conflict | GitRefused: ...
