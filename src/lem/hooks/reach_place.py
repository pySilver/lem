"""The places of a task's session that the reach hook compares with, found with no git started:
the main checkout, the task's worktree and its folder, and the task's branch.

The main checkout is the one of the session's project, `CLAUDE_PROJECT_DIR` (the folder `lem
session open` started the session in, the same for its builders), and of the event's `cwd` only
when that is not set: a Bash call from `/tmp` that names the main checkout with `git -C` still has
a worktree to compare with. The task's worktree is `MAIN/.lem/worktrees/$LEM_TASK` and its folder
`MAIN/.lem/state/tasks/$LEM_TASK`; its branch is `branch` of the task's record there, read with
`json` since a hook runs no `lem` command.

A path is one of these places when its text is under the place's, or when the disk says it is the
same folder: the path, or a folder above it, from the nearest one that exists up to `/`, has the
place's device and file number (`os.path.samestat`). The real path keeps the letter case an agent
wrote, and on a volume that does not tell case apart (macOS's default) `/w/REPO` is the folder of
the checkout `/w/repo`; on one that does, it is another folder, and the disk says so too. A fold
of the case would take two folders for one there, and would miss a folder's other names. A folder
that does not stat is no match, and the look never raises: a fault of the rule lets the call
through with a warning (`reach.faulted`).
"""

import os
from typing import NamedTuple

from lem.hooks import raw, where

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping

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
    """Whether `path` is the folder `folder` or under it: by its text, or on the disk, where
    `path` or a folder above it, up to `/`, is `folder` (a new file in a new folder of the
    checkout is under it too)."""
    if path == folder or path.startswith(f"{folder.rstrip('/')}/"):
        return True
    mark = stat_of(folder)
    if mark is None:
        return False
    return any(is_same(here, mark) for here in above(path))


def same_folder(path: str, folder: str) -> bool:
    """Whether `path` names the folder `folder`: by its text, or on the disk."""
    if path == folder:
        return True
    mark = stat_of(folder)
    return mark is not None and is_same(path, mark)


def above(path: str) -> Iterator[str]:
    """`path`, then each folder above it, up to `/`."""
    here = path
    yield here
    while here != "/":
        here = where.parent(here)
        yield here


def is_same(path: str, mark: os.stat_result) -> bool:
    """Whether the file `path` is the one of `mark`; False when it does not stat."""
    found = stat_of(path)
    return found is not None and os.path.samestat(found, mark)


def stat_of(path: str) -> os.stat_result | None:
    """The disk's facts of the file `path`, through its links; None when it does not stat (it
    is gone, not made yet, or not a name the disk takes)."""
    try:
        return os.lstat(os.path.realpath(path))
    except OSError, ValueError:
        return None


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
    file of git there does not read. The checkouts are compared as folders on the disk, so
    that a place or a session's folder named in another letter case is the same checkout."""
    main = where.checkout_of(place)
    if main is None or not same_folder(main, task.main):
        return OUTSIDE
    own = where.checkout_of(place, main=False)
    worktree = os.path.realpath(task.worktree)
    return OURS if own is not None and same_folder(own, worktree) else OTHER
