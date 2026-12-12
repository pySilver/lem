"""The start of a board server as a process of its own: `lem serve run` of this install, with no
terminal, its output in `serve.log` of Lem's home folder.

The child imports Lem from the package folder of the process that starts it (`PYTHONPATH`), so
that the server runs the install whose `lem serve ensure` decided to start it, whichever `lem`
comes first on the PATH.
"""

import contextlib
import subprocess
import sys
import time
from typing import TYPE_CHECKING

from lem.board import client
from lem.board.facts import Facts
from lem.kernel import clock, folders, paths
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path


LOG = "serve.log"
# The size past which a start keeps only the newest half of the log (`serve.LOG_CAP` on `main`).
LOG_CAP = 1_000_000
# How long a start may take until the server answers, in seconds, and how often it is asked.
# A start needs about 1.4 s of CPU before its first answer (1.33 to 1.54 s in five starts on the
# owner's MacBook Pro, ten cores, at load averages of 35 to 38, 2026-11-30); at load averages of
# 43 to 95 the same day, six server journeys there gave no answer in 10 s. 30 s is a guess with
# room for a load of 95, not a measurement; a good start returns at its first answer, so only a
# server that never answers waits it out.
START_WAIT = 30.0
POLL = 0.1
# The last lines of the log that a failed start shows.
TAIL = 4


def command(port: int) -> list[str]:
    """`lem serve run --port PORT` of this interpreter, with no bytecode written, no unsafe
    folder on the path, and no user site."""
    words = ("serve", "run", "--port", str(port))
    return [sys.executable, "-B", "-P", "-s", "-m", "lem", *words]


def trimmed(log: Path) -> None:
    """Keep the newest half of the log when it grew past LOG_CAP.

    The half is of the file's size now, which a long run of the server takes far past the cap,
    and it starts at the first line start in it, so that no line is cut in two; a log still past
    the cap after the cut is halved again at the next start. The kept bytes go to the start of
    the same file, which is then cut to their length: whoever holds the log open to append (the
    hook that started this `lem serve ensure`) goes on writing at its new end.
    """
    with contextlib.suppress(FileNotFoundError):
        size = log.stat().st_size
        if size <= LOG_CAP:
            return
        with log.open("r+b") as text:
            text.seek(size - size // 2 - 1)
            kept = text.read()
            text.seek(0)
            text.write(whole_lines(kept))
            text.truncate()


def whole_lines(tail: bytes) -> bytes:
    """The bytes after the first of `tail`, from the first line start in them: the first byte of
    `tail` is the one before them, so they start a line when it ends one. With no line start in
    them, nothing: the one line they hold is not whole."""
    _, newline, rest = tail.partition(b"\n")
    return rest if newline else b""


def logged(home: Path, line: str) -> None:
    """One line, with its moment, in the server's log of Lem's home folder `home`."""
    moment = clock.now().isoformat()
    folders.home_marked(home)
    with (home / LOG).open("a", encoding="utf-8") as log:
        log.write(f"{moment} {line}\n")


def launched(
    port: int, home: Path, environ: Mapping[str, str]
) -> subprocess.Popen[bytes]:
    """Start the server's process in a session of its own, its output in the log."""
    folders.home_marked(home)
    package = str(paths.PACKAGE.parent)
    moment = clock.now().isoformat()
    trimmed(home / LOG)
    with (home / LOG).open("ab") as log:
        log.write(f"{moment} lem serve ensure: port {port}\n".encode())
        log.flush()
        return subprocess.Popen(
            command(port),
            cwd=home,
            env={**environ, "PYTHONPATH": package},
            stdin=subprocess.DEVNULL,
            stdout=log,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )


def ended(code: int, home: Path) -> Refusal:
    """The refusal of a server that ended at its start, with the last lines it logged."""
    log = home / LOG
    said = " ".join(
        log.read_text(encoding="utf-8", errors="replace").splitlines()[-TAIL:]
    )
    return Refusal(
        "server-start",
        f"the board server ended at its start with status {code}: {said}",
        f"read its log, {log}, and name another port when this one is held",
    )


def started(port: int, home: Path, environ: Mapping[str, str]) -> Facts:
    """Start a server on the port and wait until it answers as itself."""
    child = launched(port, home, environ)
    deadline = time.monotonic() + START_WAIT
    while time.monotonic() < deadline:
        code = child.poll()
        if code is not None:
            raise ended(code, home)
        with contextlib.suppress(Refusal):
            facts = client.ask(port, home)
            if isinstance(facts, Facts) and facts.pid == child.pid:
                # it runs on its own now: nobody waits for its status
                child.returncode = 0
                return facts
        time.sleep(POLL)
    log = home / LOG
    raise Refusal(
        "server-start-timeout",
        f"the board server (pid {child.pid}) gave no answer in {START_WAIT:g} s. "
        "It may still start and open the configured door.",
        f"the owner checks the address with LEM_SERVE=off lem serve ensure or reads {log}",
    )
