"""The facts beside a task's record that a view reads: the newest commit of its branch, a backlog
item the branch adds, and a file of its folder."""

from lem.records.base import Frozen, Moment, Sha


class Commit(Frozen, frozen=True, kw_only=True):
    """The newest commit of a task's branch: its id, its subject, and when it was committed,
    None when the branch has no commit of its own."""

    sha: Sha
    subject: str
    at: Moment | None = None


class Filed(Frozen, frozen=True, kw_only=True):
    """A backlog item the task's branch adds: its path, title and any problem with its head."""

    path: str
    title: str
    problem: str | None = None


class Stat(Frozen, frozen=True, kw_only=True):
    """A file's path, its bytes, and when it changed."""

    path: str
    size: int
    changed: Moment


class PlanFile(Frozen, frozen=True, kw_only=True):
    """The worktree plan's file facts and the text the board could read."""

    stat: Stat
    text: str | None
