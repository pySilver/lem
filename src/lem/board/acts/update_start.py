"""The start of the update of Lem on the owner's confirm: `lem update --to NUMBER --plan DIGEST
--yes` of the installed app, as a process of its own (`docs/plans/2026-12-13-board-offers-the-new-
release-with-its-changelog.md`, task 3; question 10, decision 16).

The update runs in a session of its own, with no input and its output in the server's log, so
that the server's hand-over after the brew step (`handover.py`) does not end it: a pipe to this
server would break when the server stops, and the update's next line would fail. The start waits
at most WAIT seconds for the update's first line, `attempt: ID` (`app/update/record.py`): the id
of the run it started, or of the run that holds the update's lock, which it read from the log
after the place the log ended at the start. The installed app is the one an update keeps in its
place (`replaced.successor`): Homebrew's `opt/lem/bin/lem` for a keg.
"""

import subprocess
import sys
import time
from pathlib import Path
from typing import TYPE_CHECKING, BinaryIO

from lem.app.update import record
from lem.board import replaced, start
from lem.board.handover import IMPORTS
from lem.kernel import clock, folders, paths

if TYPE_CHECKING:
    from collections.abc import Mapping

# How long the start waits for the update's first line, in seconds. A guess: the update takes
# its lock and names its attempt before it asks GitHub, so its first line comes after its import.
WAIT = 5.0
POLL = 0.1
# The last lines of the log that a start with no first line shows.
TAIL = 4


class NotStarted(Exception):
    """The update did not start, or said no first line in time: why, in the owner's words."""


def argv_of(command: Path, target: str, plan: str) -> list[str]:
    """The update's command, with the release and the plan's digest the owner confirmed."""
    return [str(command), "update", "--to", target, "--plan", plan, "--yes"]


def command_of(environ: Mapping[str, str]) -> Path:
    """The installed app's `lem`, the one an update keeps in its place."""
    found = replaced.successor(paths.PACKAGE, Path(sys.executable), environ)
    if found is None:
        raise NotStarted(
            "no installed Lem is on the board server's search path, so no update started"
        )
    return found


def launched(
    target: str, plan: str, home: Path, environ: Mapping[str, str]
) -> tuple[subprocess.Popen[bytes], int]:
    """Start the update to `target` with the plan of digest `plan`, its output in the
    server's log; with the place in the log its output starts at."""
    argv = argv_of(command_of(environ), target, plan)
    log = folders.home_marked(home) / start.LOG
    with log.open("ab") as out:
        offset = headed(out, argv)
        return spawned(argv, out, environ), offset


def headed(out: BinaryIO, argv: list[str]) -> int:
    """Write the start's line into the server's log `out`, and give where the log ends."""
    moment = clock.now().isoformat()
    out.write(f"{moment} lem serve: the owner's confirm starts {argv}\n".encode())
    out.flush()
    return out.tell()


def spawned(
    argv: list[str], out: BinaryIO, environ: Mapping[str, str]
) -> subprocess.Popen[bytes]:
    """Start `argv` in a session of its own, with no input, its output in `out` and the
    server's environment without its package on the import path."""
    told = {name: word for name, word in environ.items() if name != IMPORTS}
    try:
        return subprocess.Popen(
            argv,
            cwd="/",
            env=told,
            stdin=subprocess.DEVNULL,
            stdout=out,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
    except OSError as error:
        raise NotStarted(f"`{argv[0]} update` did not start: {error}") from error


def after(log: Path, offset: int) -> list[str]:
    """The lines of the log after `offset`; none when it does not read."""
    try:
        with log.open("rb") as text:
            text.seek(offset)
            return text.read().decode(errors="replace").splitlines()
    except OSError:
        return []


def first_of(log: Path, offset: int) -> str | None:
    """The attempt id of the first line `attempt: ID` in the log after `offset`, if any."""
    named = map(record.named, after(log, offset))
    return next(filter(None, named), None)


def ended(
    child: subprocess.Popen[bytes], log: Path, offset: int, late: float | None
) -> None:
    """Refuse a start whose update ended with no first line, or, `late` past the wait of that
    many seconds, said none in time."""
    code = child.poll()
    if code is not None:
        last = after(log, offset)[-TAIL:]
        said = " ".join(last) or "nothing"
        raise NotStarted(
            f"the update ended with status {code} before it named its attempt: {said}"
        )
    if late is not None:
        raise NotStarted(
            f"the update named no attempt in {late:g} s; the server's log, {log}, holds "
            "what it said"
        )


def started(
    target: str,
    plan: str,
    home: Path,
    environ: Mapping[str, str],
    wait: float = WAIT,
) -> str:
    """Start the update to `target` with the plan of digest `plan`, and give the attempt id of
    its first line: the run it started, or the one that holds the lock."""
    child, offset = launched(target, plan, home, environ)
    log = home / start.LOG
    deadline = time.monotonic() + wait
    while True:
        found = first_of(log, offset)
        if found is not None:
            return found
        ended(child, log, offset, wait if time.monotonic() >= deadline else None)
        time.sleep(POLL)
