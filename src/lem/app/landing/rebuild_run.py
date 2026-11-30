"""The commands of a rebuild in a stopped rebase of `base`, each run as `checks.setup` runs its
commands (`app/tasks/setup.py`): by `/bin/sh -c` at the root of the task's worktree, in a process
group of its own, its output appended to `rebuild.log` of the task's folder.

A command that runs past its time limit is stopped with its whole group, and so noted in the log.
`lem land base` runs in the foreground of the session's shell, where no guard of a stopped
session looks, so a build that does not end would hold the task's step lock with the rebase in
progress until the agent's own limit on a shell call cut it (ten minutes in Claude Code). Five
minutes is a guess below that limit; no build was timed for it (the plan of the task
`built-file-conflict-runs-its-build`, 2026-11-30, decision "A time limit of five minutes on each
command").
"""

import os
import subprocess
from typing import TYPE_CHECKING

from lem.kernel import procs
from lem.model.landing.rebuild import Ran

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

LOG = "rebuild.log"
SHELL = "/bin/sh"
# The longest one command of a rebuild runs, in seconds (a guess, unmeasured).
LIMIT = 300.0
# The waits after the term and after the kill of a command stopped at its limit, in seconds
# (unmeasured estimate).
TERM_GRACE = 5.0
KILL_GRACE = 5.0


def ended(proc: subprocess.Popen[bytes], limit: float) -> int | None:
    """The exit of `proc`, or None once its group is stopped at `limit` seconds."""
    try:
        return proc.wait(timeout=limit)
    except subprocess.TimeoutExpired:
        procs.stop_group(proc, TERM_GRACE, KILL_GRACE, whole_group=True)
        return None


def ran(command: str, worktree: Path, log: Path, limit: float) -> Ran:
    """Run one command of a rebuild in `worktree`, its output and its end appended to `log`,
    stopped at `limit` seconds."""
    with log.open("ab") as out:
        out.write(f"$ {command}\n".encode())
        out.flush()
        argv = [SHELL, "-c", command]
        code = ended(procs.start_group(argv, worktree, os.environ, out), limit)
        end = f"stopped at {limit:g} seconds" if code is None else f"exit {code}"
        out.write(f"{end}\n".encode())
    return Ran(command=command, exit=code)


def each(commands: Iterable[str], worktree: Path, log: Path) -> tuple[Ran, ...]:
    """Run `commands` one by one, up to the first that does not end with exit 0."""
    done: list[Ran] = []
    for command in commands:
        one = ran(command, worktree, log, LIMIT)
        done.append(one)
        if one.exit != 0:
            break
    return tuple(done)
