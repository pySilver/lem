"""The items `lem land alike` reads, and Jev's scores of the finding against them: each item of
the backlog folder as the task's tip holds it, and each item another open task's branch adds,
as that branch's tip holds it (`app/landing/backlog_elsewhere.py`), keyed `SLUG:PATH` for Jev.

It reads the worktree and asks Jev; it takes no lock and writes nothing.
"""

from typing import TYPE_CHECKING

from lem.app.landing import backlog, backlog_elsewhere, judge_same
from lem.app.tasks import where
from lem.kernel.errors import Refusal
from lem.model.landing.elsewhere import Elsewhere
from lem.model.landing.items import BacklogItem
from lem.ports.judge import NotAsked
from lem.records.base import Frozen
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app import wiring
    from lem.model.landing.items import Defect

OFF = NotAsked(why="off in the settings")
type Said = dict[str, float | None] | NotAsked


class Shelved(Frozen, frozen=True, kw_only=True):
    """The items `alike` reads: those of the own tip, and those of other open branches."""

    own: tuple[BacklogItem, ...] = ()
    elsewhere: tuple[Elsewhere, ...] = ()

    def every(self) -> tuple[BacklogItem, ...]:
        """Each item under its key, as Jev reads it."""
        return (*self.own, *(one.keyed() for one in self.elsewhere))


def worktree_of(workspace: places.Workspace, slug: str) -> Path:
    """The task's worktree, refused when it is not there."""
    tasks.read(workspace.state, slug)
    path = where.worktree(workspace, slug)
    if not (path / ".git").exists():
        raise Refusal(
            "no-worktree",
            f"the task has no worktree at {path}, and `alike` reads the backlog folder as the "
            "task's tip holds it",
            f"lem task worktree {slug} makes it",
        )
    return path


def asked_of(
    workspace: places.Workspace, slug: str, defect: Defect, ports: wiring.Ports
) -> tuple[Shelved, Said]:
    """The items at the tip of the task's worktree and those each other open task's branch
    adds, and Jev's scores of the finding against them, or why Jev was not asked."""
    worktree, git = worktree_of(workspace, slug), ports.git
    tip = git.tip(worktree, "HEAD") or ""
    shelved = Shelved(
        own=backlog.at_tip(git, worktree, tip),
        elsewhere=backlog_elsewhere.others(git, workspace, slug),
    )
    if not shelved.every() or not judge_same.sends(workspace.checkout):
        return shelved, OFF
    return shelved, judge_same.asked(ports.judge, defect, shelved.every(), {})
