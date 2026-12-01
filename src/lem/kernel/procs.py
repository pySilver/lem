"""A command's process group, and its stop.

Each command of a project's checks starts in a process group of its own, so that what it starts
(a server a test put up, a worker) ends with it. The stop sends the group a term, waits, and
sends a kill to what is left: a test that ignores a term must not run on with a lock free. Two
waits are in use, and each caller keeps its own: the landing waits for the whole group to end
(`whole_group`), the criteria's check and a serial run for the command's first process only.

A heavy test run holds a place of the machine by an open lock file whose descriptor every
command of the run inherits, so that the place is free only when the last process of the run
ends (`app/landing/checks_place.py`). The run names that descriptor in `PLACE`, and each command
started here gets it (`passed`).
"""

import contextlib
import os
import signal
import subprocess
import time
from pathlib import Path
from typing import IO, TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Mapping

type Environment = Mapping[str, str]
type Output = IO[bytes] | int | None

# How often the wait for a whole group looks whether a process of it is left, in seconds.
POLL = 0.05
# The variable that names the place a run holds, as `DESCRIPTOR:PROCESS:PATH`: the open lock
# file, the run's own process and the file.
PLACE = "LEM_PLACE"


def passed(env: Environment) -> tuple[int, ...]:
    """The descriptor of the place that `PLACE` of `env` names, when it is open in this process
    and is that file; none else, as in a process that did not inherit it."""
    number, _, rest = env.get(PLACE, "").partition(":")
    path = rest.partition(":")[2]
    if not number.isdigit() or not path:
        return ()
    descriptor = int(number)
    return (descriptor,) if opened_as(descriptor, Path(path)) else ()


def opened_as(descriptor: int, path: Path) -> bool:
    """Whether `descriptor` is open in this process on the file `path`."""
    try:
        here, there = os.fstat(descriptor), path.stat()
    except OSError:
        return False
    return (here.st_dev, here.st_ino) == (there.st_dev, there.st_ino)


def start_group(
    argv: list[str], cwd: Path, env: Environment, output: Output
) -> subprocess.Popen[bytes]:
    """Start `argv` in `cwd` as the leader of a new process group, its output and errors both
    to `output` (a file, a `subprocess` constant, or None for the caller's), nothing on its
    standard input, and the descriptor of the run's place (`passed`)."""
    return subprocess.Popen(
        argv,
        cwd=cwd,
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=output,
        stderr=None if output is None else subprocess.STDOUT,
        start_new_session=True,
        pass_fds=passed(env),
    )


def group_gone(proc: subprocess.Popen[bytes], seconds: float) -> bool:
    """Whether no process of the group of `proc` is left within `seconds`."""
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        try:
            os.killpg(proc.pid, 0)
        except ProcessLookupError, PermissionError:
            return True
        if proc.poll() is None:
            with contextlib.suppress(subprocess.TimeoutExpired):
                proc.wait(timeout=POLL)
        else:
            time.sleep(POLL)
    return False


def signalled(proc: subprocess.Popen[bytes], sign: int) -> bool:
    """Send `sign` to the group of `proc` (0 only asks whether it is there); False when the
    group is gone or not this user's."""
    try:
        os.killpg(proc.pid, sign)
    except ProcessLookupError, PermissionError:
        return False
    return True


def leader_ended(proc: subprocess.Popen[bytes], grace: float) -> bool:
    """Whether `proc` ended within `grace` seconds and left no process in its group."""
    try:
        proc.wait(timeout=grace)
    except subprocess.TimeoutExpired:
        return False
    return not signalled(proc, 0)


def stop_group(
    proc: subprocess.Popen[bytes],
    term_grace: float,
    kill_grace: float,
    *,
    whole_group: bool,
) -> None:
    """End the group of `proc`: a term, then a kill. With `whole_group` the kill goes only to a
    group still there `term_grace` seconds after the term; without, it goes to what is left as
    soon as `proc` ended. `kill_grace` is the wait after the kill."""
    for sign, grace in ((signal.SIGTERM, term_grace), (signal.SIGKILL, kill_grace)):
        if not signalled(proc, sign):
            return
        ended = group_gone(proc, grace) if whole_group else leader_ended(proc, grace)
        if ended:
            return
