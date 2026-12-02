"""The test processes that a run of the checks before this one left behind, which a run again
waits for (`fixed_run.py`): a run that died (its session ended, the machine slept, a kill) frees
the task's step lock and its place, but each command of it runs in a process group of its own
(`kernel/procs.py`), which goes on.

Such a process works in the task's worktree or in a worktree of its criteria's check
(`SLUG.red-tip`, `SLUG.red-base` beside it, `checks_red_places.py`), is in a session that a
command's group started (its session is its group), which is not the caller's own session or a
parent's, and is an orphan: the system took it, or the leader of its group, when the run that
started it died. A command of a run that lives has that run as its parent, and a shell of the
task's session has its agent. Process ids only: what cannot be read counts as gone.
"""

import contextlib
import os
from typing import TYPE_CHECKING

import psutil

if TYPE_CHECKING:
    from pathlib import Path

RED = ".red-"
# The process that takes an orphan as its child.
SYSTEM = 1


def left(worktree: Path) -> tuple[int, ...]:
    """The processes that a run before this one left in the task's worktree, by id."""
    own, where = mine(), os.path.realpath(worktree)
    others = (one for one in psutil.process_iter() if one.pid not in own)
    found = [one.pid for one in others if stays(one, where, own)]
    return tuple(sorted(found))


def mine() -> frozenset[int]:
    """The ids of this process and its parents, and of their sessions."""
    chain = [psutil.Process(), *psutil.Process().parents()]
    ids = {one.pid for one in chain}
    for one in chain:
        with contextlib.suppress(OSError):
            ids.add(os.getsid(one.pid))
    return frozenset(ids)


def stays(process: psutil.Process, worktree: str, own: frozenset[int]) -> bool:
    """Whether `process` is a command of a run of the checks before this one, in `worktree`."""
    try:
        session, cwd = led(process)
    except OSError, psutil.Error:
        return False
    if not cwd or session in own or not orphan(process, session):
        return False
    inside = (f"{worktree}/", f"{worktree}{RED}")
    return cwd == worktree or cwd.startswith(inside)


def orphan(process: psutil.Process, leader: int) -> bool:
    """Whether the system took `process`, or the leader of its group, as its child."""
    parents: set[int] = set()
    for one in (process.pid, leader):
        with contextlib.suppress(psutil.Error):
            parents.add(psutil.Process(one).ppid())
    return SYSTEM in parents


def led(process: psutil.Process) -> tuple[int, str]:
    """The session of `process`, and its folder when its session is its group (a command's
    group started it), else none."""
    pid = process.pid
    session = os.getsid(pid)
    return session, process.cwd() if session == os.getpgid(pid) else ""
