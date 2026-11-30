"""The commands of a rebuild in a stopped rebase of `base`, each run as `checks.setup` runs its
commands (`app/tasks/setup.py`): by `/bin/sh -c` at the root of the task's worktree, in a process
group of its own, its output appended to `rebuild.log` of the task's folder.

The command's whole group is stopped however its step ends: when the command exits, so that a
process it left running writes nothing into the worktree after Lem read what changed; at its
time limit, so noted in the log; and when a term, an interrupt or a hangup stops `lem land base`
during the command, so noted too, after which Lem ends as the signal says.

`lem land base` runs in the foreground of the session's shell, where no guard of a stopped
session looks, so a build that does not end would hold the task's step lock with the rebase in
progress until the agent's own limit on a shell call cut it (ten minutes in Claude Code). Five
minutes is a guess below that limit; no build was timed for it (the plan of the task
`built-file-conflict-runs-its-build`, 2026-11-30, decision "A time limit of five minutes on each
command").
"""

import contextlib
import dataclasses
import os
import signal
import subprocess
from typing import IO, TYPE_CHECKING

from lem.kernel import procs
from lem.model.landing.rebuild import Ran

if TYPE_CHECKING:
    from collections.abc import Generator, Iterable
    from pathlib import Path

LOG = "rebuild.log"
SHELL = "/bin/sh"
# The longest one command of a rebuild runs, in seconds (a guess, unmeasured).
LIMIT = 300.0
# The waits after the term and after the kill of a command stopped at its limit, in seconds
# (unmeasured estimate).
TERM_GRACE = 5.0
KILL_GRACE = 5.0
# The signals that stop `lem land base` during a command.
STOPS = (signal.SIGTERM, signal.SIGINT, signal.SIGHUP)


@dataclasses.dataclass(kw_only=True, slots=True)
class Stop:
    """The first signal of `STOPS`, which goes up as `InterruptedError` once the command's group
    is known (`arm`): a signal that came while the command started, before `procs.start_group`
    gave its process back, is kept until then, since a raise there would leave the group
    running with no one to stop it. A later signal changes nothing."""

    armed: bool = False
    number: int | None = None

    def __call__(self, number: int, _frame: object) -> None:
        """Keep the first signal, and raise it at once when armed."""
        if self.number is not None:
            return
        self.number = number
        if self.armed:
            raise InterruptedError(number)

    def arm(self) -> None:
        """Raise each first signal from here on, and one kept already at once."""
        self.armed = True
        if self.number is not None:
            raise InterruptedError(self.number)


@contextlib.contextmanager
def trapped() -> Generator[Stop]:
    """While held, the signals of `STOPS` that the process does not ignore go to the `Stop` it
    gives; after, each is as before."""
    stop = Stop()
    before = {sign: signal.getsignal(sign) for sign in STOPS}
    for sign, action in before.items():
        if action != signal.SIG_IGN:
            signal.signal(sign, stop)
    try:
        yield stop
    finally:
        for sign, action in before.items():
            signal.signal(sign, action)


def stopped(proc: subprocess.Popen[bytes]) -> None:
    """Stop the whole group of `proc`; at once when it is gone already."""
    procs.stop_group(proc, TERM_GRACE, KILL_GRACE, whole_group=True)


def waited(proc: subprocess.Popen[bytes], limit: float, stop: Stop) -> int | None:
    """The exit of `proc`, or None at `limit` seconds; its group is stopped either way. `stop`
    is armed first, so a signal kept while `proc` started goes up before the wait."""
    stop.arm()
    try:
        return proc.wait(timeout=limit)
    except subprocess.TimeoutExpired:
        return None
    finally:
        stopped(proc)


def ended(command: str, worktree: Path, out: IO[bytes], limit: float) -> int | None:
    """Run `command` by the shell in a group of its own, and give its exit, or None at `limit`
    seconds, once no process of the group is left. A signal of `STOPS` stops the group and goes
    up as `InterruptedError`, one that came while the command started as soon as its group is
    known; one that cut the stop of the group runs the stop again, whole."""
    with trapped() as stop:
        proc = procs.start_group([SHELL, "-c", command], worktree, os.environ, out)
        try:
            return waited(proc, limit, stop)
        except InterruptedError:
            stopped(proc)
            raise


def ran(command: str, worktree: Path, log: Path, limit: float) -> Ran:
    """Run one command of a rebuild in `worktree`, its output and its end appended to `log`,
    stopped at `limit` seconds; a signal of `STOPS` is noted in `log`, and then ends the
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
