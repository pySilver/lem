"""One command in a process group of its own, so that what it starts ends with it when the run
is stopped: a term, three seconds, a kill, three seconds more; the run then exits as the signal
says (`project.cmd_serial` on `main`).

A command starts with the descriptors of Python's default, its standard three only; `lem fence`
alone keeps every descriptor its shell passed (`keep_fds`), so that a test's word such as the
`/dev/fd/63` of a `<(...)` still reads: `bash -n <(printf 'true\n')` exits 126 through a Python
subprocess with the default and 0 with every descriptor kept (run on 2026-11-30). Either way the
command gets the descriptor of the place its run holds (`kernel/procs.py`, `passed`): with
`keep_fds` because the place's descriptor is inheritable, else by name."""

import os
import signal
import subprocess
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING

from lem.app.landing import checks_stop
from lem.kernel import procs

if TYPE_CHECKING:
    from collections.abc import Generator

# The signals that stop a run, and what a shell adds to a signal's number for its exit.
STOPS = (signal.SIGTERM, signal.SIGINT, signal.SIGHUP)
SIGNALLED = 128
# How long the command's group has after the term, then after the kill, in seconds.
GRACE = 3.0


@contextmanager
def trapped() -> Generator[None]:
    """The signals of `STOPS` stop the run once while it is held (`checks_stop.Stopper`), and
    are as before after."""
    stopper = checks_stop.Stopper()
    before = {sign: signal.signal(sign, stopper) for sign in STOPS}
    try:
        yield
    finally:
        for sign, action in before.items():
            signal.signal(sign, action)


def waited(proc: subprocess.Popen[bytes]) -> int:
    """The command's exit, or the exit of the signal that stopped the run."""
    try:
        return proc.wait()
    except InterruptedError as stop:
        return SIGNALLED + stop.args[0]


def argv_of(command: tuple[str, ...]) -> list[str]:
    """One word is a line for the shell; more are the command's own words."""
    if len(command) == 1:
        return ["/bin/sh", "-c", command[0]]
    return list(command)


@contextmanager
def started(
    argv: list[str], *, keep_fds: bool = False
) -> Generator[subprocess.Popen[bytes]]:
    """The command started in a group of its own, which is stopped however the run ends; it
    keeps the caller's standard input, output and errors, the descriptor of the run's place, and
    with `keep_fds` every other descriptor the caller has open."""
    proc = subprocess.Popen(
        argv,
        cwd=Path.cwd(),
        env=os.environ,
        start_new_session=True,
        close_fds=not keep_fds,
        pass_fds=() if keep_fds else procs.passed(os.environ),
    )
    try:
        yield proc
    finally:
        procs.stop_group(proc, GRACE, GRACE, whole_group=False)


def exited(command: tuple[str, ...], *, keep_fds: bool = False) -> int:
    """Run the command and give its exit, its group stopped after it; `keep_fds` passes it
    every descriptor this process has open."""
    with trapped(), started(argv_of(command), keep_fds=keep_fds) as proc:
        return waited(proc)
