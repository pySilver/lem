"""The places of a task's session that the reach hook compares with, found with no git started:
the main checkout, the task's worktree and its folder, and the task's branch.

The main checkout is the one of the session's project, `CLAUDE_PROJECT_DIR` (the folder `lem
session open` started the session in, the same for its builders), and of the event's `cwd` only
when that is not set: a Bash call from `/tmp` that names the main checkout with `git -C` still has
a worktree to compare with. The task's worktree is `MAIN/.lem/worktrees/$LEM_TASK` and its folder
`MAIN/.lem/state/tasks/$LEM_TASK`; its branch is `branch` of the task's record there, read with
`json` since a hook runs no `lem` command.
"""

import os
from typing import NamedTuple

from lem.hooks import raw, where

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Mapping

WORKTREES = ".lem/worktrees"
TASKS = f"{where.STATE}/tasks"
RECORD = "task.json"
HOME = "~"
# The marks of a folder named with a variable or a command, which a hook cannot tell.
UNTOLD = frozenset("$`")
# What a place of git is to the task: its own worktree, another checkout of its repository (the
# main checkout or another worktree), or a folder of no checkout of that repository.
OURS = "ours"
OTHER = "other"
OUTSIDE = "outside"


class Task(NamedTuple):
    """The main checkout of a task's session, the task's worktree and its folder, each a real
    path."""

    main: str
    worktree: str
    folder: str

    def branch(self) -> str | None:
        """The task's branch, as its record names it; None when the record does not read or
        names none."""
        import json

        try:
            found = json.loads(raw.read_bytes(f"{self.folder}/{RECORD}"))
        except OSError, ValueError:
            return None
        task = found.get("task") if isinstance(found, dict) else None
        named = task.get("branch") if isinstance(task, dict) else None
        return named if isinstance(named, str) and named else None


def task_of(found: raw.Event, environ: Mapping[str, str]) -> Task | None:
    """The places of the session's task (`LEM_TASK`); None for a session of no task, or one
    whose project is no checkout."""
    slug = where.slug_of(environ)
    if slug is None:
        return None
    project = environ.get("CLAUDE_PROJECT_DIR") or raw.text(found, "cwd")
    main = where.checkout_of(project) if project else None
    if main is None:
        return None
    return Task(
        main=main,
        worktree=f"{main}/{WORKTREES}/{slug}",
        folder=f"{main}/{TASKS}/{slug}",
    )


def inside(path: str, folder: str) -> bool:
    """Whether `path` is the folder `folder` or under it."""
    return path == folder or path.startswith(f"{folder.rstrip('/')}/")


def folder(base: str | None, named: str) -> str | None:
    """The real path of the folder `named` from the folder `base`; None when Lem cannot tell
    it: a word with a variable or a command in it, or a relative one from an unknown folder."""
    if not named:
        return base
    whole = homed(named)
    if whole is None or UNTOLD.intersection(whole):
        return None
    if base is None and not whole.startswith("/"):
        return None
    return where.resolved(base or "/", whole)


def homed(named: str) -> str | None:
    """`named` with a leading `~` as the home folder; None for another person's (`~name`)."""
    if named != HOME and not named.startswith(f"{HOME}/"):
        return None if named.startswith(HOME) else named
    home = os.environ.get("HOME", "")
    return "".join((home, named[1:]))


def kind_of(task: Task, place: str) -> str:
    """What the folder `place` is to the task: `OURS`, `OTHER` or `OUTSIDE`; OSError when a
    file of git there does not read."""
    main = where.checkout_of(place)
    if main is None or main != task.main:
        return OUTSIDE
    own = where.checkout_of(place, main=False)
    return OURS if own == os.path.realpath(task.worktree) else OTHER
