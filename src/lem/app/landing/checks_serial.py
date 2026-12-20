"""`lem serial -- COMMAND...`: one command under the repository's one lock for the tests that two
tasks cannot run at the same time (`checks.serial`), with its exit status given back. Another
run that holds the lock is waited for, and the wait says on standard error who holds it. The
lock is the kernel's, so it goes with its process however that ends: a stale lock file of a
dead process blocks nothing. The command runs in a process group of its own
(`checks_group.py`). Its command has the time limit of `lem fence` (`fence_run.limit_of`): past
30 minutes the run stops it, says so with the name `lem serial` and exits with
`checks_group.LIMITED`; a run under Lem's own checks, such as a landing's serial step, or
inside a run that holds a place, has no limit of its own. The gate comes before the lock, as in
a landing, so no run waits for a place or its turn while it holds the lock that a landing which
holds a place waits for. A wait for the lock that may lend its place lends it while it waits,
and takes the lock and its place back at one moment (`checks_lend.py`): a `lem serial` that
holds its own place, one that a landing started, whose parent holds the landing's place
(`checks_lender.of_serial`), and the browser level of Lem's test entry under a landing
(`checks_lender.of_entry`).
"""

import os
import sys
from contextlib import ExitStack, contextmanager
from pathlib import Path
from typing import IO, TYPE_CHECKING

from lem.app.landing import (
    checks_gate,
    checks_group,
    checks_lend,
    checks_lender,
    checks_tellers,
    fence_run,
)
from lem.kernel import clock, locks
from lem.kernel.errors import Refusal
from lem.store import guard, places

if TYPE_CHECKING:
    from collections.abc import Generator, Mapping, Sequence
    from io import TextIOWrapper

LOCK = "serial.lock"


def words_of(words: Sequence[str]) -> tuple[str, ...]:
    """The command's words, past a leading `--`; a call with none is refused."""
    leading = words[:1] == ("--",)
    found = tuple(words[1:] if leading else words)
    blank = not "".join(found).strip()
    if blank:
        raise Refusal(
            "serial-call",
            "lem serial takes the command to run, and this call gives none",
            "lem serial -- COMMAND ..., or one quoted line for the shell",
        )
    return found


@contextmanager
def holding(
    path: Path, shown: str, lender: checks_lender.Lender | None = None
) -> Generator[None]:
    """Hold the serial lock, waiting for its holder, with this run's line in it while held;
    a wait lends the place of `lender` when it may (`checks_lend.waited`)."""
    with path.open("a+", encoding="utf-8") as stream:
        if not locks.taken(stream):
            waits(stream, path, lender)
        named(stream, holder_line(shown))
        try:
            yield
        finally:
            named(stream, "")


def holder_line(shown: str) -> str:
    """Who holds the lock: this process, since when, where, and its command."""
    since = clock.minute(clock.now())
    return f"pid {os.getpid()}, since {since}, in {Path.cwd()}: {shown}"


def waits(
    stream: TextIOWrapper, path: Path, lender: checks_lender.Lender | None
) -> None:
    """Say who holds the lock, then wait for it."""
    stream.seek(0)
    holder = stream.read().strip() or "its holder wrote no line yet"
    sys.stderr.write(
        f"lem: another serial test holds the lock ({holder}); this one waits\n"
    )
    sys.stderr.flush()
    checks_lend.waited(stream, path, lender)


def named(stream: IO[str], line: str) -> None:
    """Write the holder's line, or empty it."""
    stream.seek(0)
    stream.truncate()
    stream.write(line)
    stream.flush()


def ran(folder: Path, words: Sequence[str], environ: Mapping[str, str]) -> int:
    """Run the command under the lock of the repository `folder` is in, after the gate
    (`gated`), and give its exit, `checks_group.LIMITED` past its limit."""
    command = words_of(words)
    workspace = places.workspace(folder)
    with ExitStack() as freeing:
        try:
            stop = acquired(freeing, workspace, " ".join(command), environ)
        except PermissionError as error:
            raise fence_run.denied(error) from error
        if stop is not None:
            return stop
        return checks_group.exited(
            command,
            environ=environ,
            limit=fence_run.limit_of(environ),
            name="lem serial",
        )


def acquired(
    freeing: ExitStack,
    workspace: places.Workspace,
    shown: str,
    environ: Mapping[str, str],
) -> int | None:
    """Take a place, then the serial lock. Release both on exit, even if the lock fails."""
    guard.writable(workspace.state)
    slug = fence_run.slug_of(environ)
    stop = gated(freeing, workspace.checkout, slug)
    if stop is None:
        lock = places.locks_folder(workspace.state) / LOCK
        lender = checks_lender.of_serial(environ, workspace, slug)
        freeing.enter_context(holding(lock, shown, lender))
    return stop


def gated(freeing: ExitStack, checkout: Path, slug: str) -> int | None:
    """Wait at the gate, whose place `freeing` gives back: before the lock, as a landing waits,
    so that no run holds the lock while it waits. None when the run may go on, else the exit of
    what stopped its wait."""
    gate = checks_gate.Gate(
        slug=slug,
        repo=checkout,
        teller=checks_tellers.Spoken(name="lem serial"),
        test=True,
    )
    freeing.callback(gate.freed)
    return fence_run.stopped(gate)
