"""One command in a process group of its own, so that what it starts ends with it when the run
is stopped: a term, three seconds, a kill, three seconds more; the run then exits as the signal
says (`project.cmd_serial` on `main`).

A command of `lem fence` or `lem serial` that an agent started has a time limit (`LIMIT`, the
owner's rule of 2026-12-10: "A test run gets a time limit (for example 30 minutes, as a test
level), then it ends and frees its place"). Past it, the run stops the command's whole group,
with a term's grace longer than the whole stop of a `lem serial` or `lem fence` nested in the
command, so that the nested run ends its own command's group before the kill can reach it; only
then it writes its line on standard error (`limit_line`), so that a write that blocks on a full
pipe never keeps the command alive, and gives the exit `LIMITED`, which counts as failed. A
term of the agent that cuts a stop of the group runs the stop again, whole, before it goes up,
so that the run never ends with the group alive (`halted`, as `rebuild_run.ended` does).

A command starts with the descriptors of Python's default, its standard three only; `lem fence`
alone keeps every descriptor its shell passed (`keep_fds`), so that a test's word such as the
`/dev/fd/63` of a `<(...)` still reads: `bash -n <(printf 'true\n')` exits 126 through a Python
subprocess with the default and 0 with every descriptor kept (run on 2026-11-30).

A command that a Codex worker started, through the developer's rule that lets Codex run `lem`
outside its sandbox, runs inside that worker's write profile again, with the network on for it
alone (`seat_profile.sandboxed`): a test's write outside the worker's reach is refused as the
worker's own write is."""

import os
import signal
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING

from lem.adapters import seat_profile
from lem.app.landing import checks_stop
from lem.kernel import procs

if TYPE_CHECKING:
    from collections.abc import Generator

# The signals that stop a run, and what a shell adds to a signal's number for its exit.
STOPS = (signal.SIGTERM, signal.SIGINT, signal.SIGHUP)
SIGNALLED = 128
# How long the command's group has after the term, then after the kill, in seconds.
GRACE = 3.0
# The time limit of a test run that an agent starts, in seconds: 30 minutes, the time limit of a
# test level (the owner, 2026-12-10). The tests' runner sets it short.
LIMIT = 1800.0
# The exit of a run stopped at its limit, that of coreutils `timeout`.
LIMITED = 124
# The term's grace of the stop at the limit: the whole stop of a nested `lem serial` or `lem
# fence` (a term, GRACE, a kill, GRACE) and one second more (an unmeasured estimate).
LIMIT_GRACE = 2 * GRACE + 1
MINUTE = 60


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


def span_of(limit: float) -> str:
    """A time limit in the words a person reads: `30 minutes`, or `2.5 seconds` when it is no
    whole number of minutes."""
    minutes, rest = divmod(limit, MINUTE)
    return f"{limit:g} seconds" if rest else f"{minutes:g} minutes"


def limit_line(name: str, limit: float) -> str:
    """What a run stopped at its limit says, as its agent reads it; `name` is the command's,
    `lem fence` or `lem serial`."""
    return f"{name}: the test ran past its time limit of {span_of(limit)}, so Lem stopped it"


def halted(
    proc: subprocess.Popen[bytes], term_grace: float, *, whole_group: bool
) -> None:
    """Stop the group of `proc`; a term that cuts the stop runs it again, whole, before it goes
    up."""
    try:
        procs.stop_group(proc, term_grace, GRACE, whole_group=whole_group)
    except InterruptedError:
        procs.stop_group(proc, term_grace, GRACE, whole_group=whole_group)
        raise


def limited(proc: subprocess.Popen[bytes], limit: float, name: str) -> int:
    """Stop the whole group of `proc` at its limit, then write `limit_line`, and give
    `LIMITED`."""
    halted(proc, LIMIT_GRACE, whole_group=True)
    sys.stderr.write(f"{limit_line(name, limit)}\n")
    sys.stderr.flush()
    return LIMITED


def waited(proc: subprocess.Popen[bytes], limit: float | None, name: str) -> int:
    """The command's exit; past `limit` seconds, `LIMITED` once its whole group is stopped and
    the line of `name` written (`limited`); the exit of the signal that stopped the wait. None
    is no limit."""
    try:
        return proc.wait(timeout=limit)
    except subprocess.TimeoutExpired:
        return limited(proc, limit or 0, name)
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
    keeps the caller's standard input, output and errors, and with `keep_fds` every other
    descriptor the caller has open. A Codex worker's command runs in that worker's write
    profile, with the network on (`seat_profile.sandboxed`)."""
    words, environ = seat_profile.sandboxed(argv, os.environ)
    proc = subprocess.Popen(
        words,
        cwd=Path.cwd(),
        env=environ,
        start_new_session=True,
        close_fds=not keep_fds,
    )
    try:
        yield proc
    finally:
        halted(proc, GRACE, whole_group=False)


def exited(
    command: tuple[str, ...],
    *,
    keep_fds: bool = False,
    limit: float | None = None,
    name: str = "lem fence",
) -> int:
    """Run the command and give its exit, its group stopped after it; `keep_fds` passes it
    every descriptor this process has open, and past `limit` seconds the run stops it and
    gives `LIMITED`, with the line of `name` (`waited`)."""
    with trapped():
        try:
            with started(argv_of(command), keep_fds=keep_fds) as proc:
                return waited(proc, limit, name)
        except InterruptedError as stop:
            return SIGNALLED + stop.args[0]
