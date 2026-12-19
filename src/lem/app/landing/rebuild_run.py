"""The commands of a rebuild in a stopped rebase of `base`, each run as `checks.setup` runs its
commands (`app/tasks/setup.py`): by `/bin/sh -c` at the root of the task's worktree, in a
process group of its own, its output appended to `rebuild.log` of the task's folder.

The command's whole group is stopped however its step ends: when the command exits, so that a
process it left running writes nothing into the worktree after Lem read what changed; at its
time limit, so noted in the log; and when a term, an interrupt or a hangup stops `lem land
base` during the command, so noted too, after which Lem ends as the signal says.

`lem land base` runs in the foreground of the session's shell, where no guard of a stopped
session looks, so a build that does not end would hold the task's step lock with the rebase in
progress until the agent's own limit on a shell call cut it (ten minutes in Claude Code). Five
minutes is a guess below that limit; no build was timed for it.
"""

import os
import signal
from typing import IO, TYPE_CHECKING

from lem.kernel import procs, stops
from lem.model.landing.rebuild import Ran

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

LOG = "rebuild.log"
SHELL = "/bin/sh"
# The longest one command of a rebuild runs, in seconds (a guess, unmeasured).
LIMIT = 300.0


def ended(command: str, worktree: Path, out: IO[bytes], limit: float) -> int | None:
    """Run `command` by the shell in a group of its own, and give its exit, or None at `limit`
    seconds, once no process of the group is left (`stops.ended`). A signal of `stops.STOPS`
    stops the group and goes up as `InterruptedError`."""
    with stops.trapped() as stop:
        proc = procs.start_group([SHELL, "-c", command], worktree, os.environ, out)
        return stops.ended(proc, limit, stop)


def ran(command: str, worktree: Path, log: Path, limit: float) -> Ran:
    """Run one command of a rebuild in `worktree`, its output and its end appended to `log`,
    stopped at `limit` seconds; a signal of `stops.STOPS` is noted in `log`, and then ends the
    process as it would have without the command."""
    with log.open("ab") as out:
        out.write(f"$ {command}\n".encode())
        out.flush()
        try:
            code = ended(command, worktree, out, limit)
        except InterruptedError as stop:
            out.write(f"stopped by signal {stop.args[0]}\n".encode())
            out.flush()
            signal.raise_signal(stop.args[0])
            raise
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
