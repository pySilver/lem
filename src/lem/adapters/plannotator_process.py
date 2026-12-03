"""One page's run of `plannotator`: its start, its ready line and its end.

The program starts in a process group of its own and writes into the page's files
(`plannotator_page`), so a page can outlive the command of Lem that opened it, and its end is
read from its files by its process id.

An open never returns with a live program and no address ("How it works", step 2): the program's
exit before its ready line is a fault with its exit status and its errors, and a program with no
ready line after `READY_SECONDS`, or with one Lem does not read, is stopped (a term, a wait, then
a kill) and the open is a fault. Plannotator swallows an error of the ready file's write and keeps
the page open (`packages/server/shared-handlers.ts`, `handleServerReady`), and with
`PLANNOTATOR_BROWSER=none` nothing else would ever end that page.
"""

import subprocess
import time
from pathlib import Path
from typing import TYPE_CHECKING

from lem.adapters.plannotator_page import PageFiles, command, errors_of
from lem.adapters.plannotator_run import PROGRAM, decoded, page_environment
from lem.adapters.plannotator_stop import POLL, stop
from lem.ports.faults import Unanswered
from lem.ports.plannotator_pages import Ready

if TYPE_CHECKING:
    from collections.abc import Mapping

    import msgspec

    from lem.ports.plannotator import Page

# How long an open waits for the page's ready line, in seconds (an unmeasured estimate, the same
# wait as `RUN_WAIT` of `src/lem/cli/doctor/look.py`).
READY_SECONDS = 10


def launched(
    argv: list[str], files: PageFiles, environ: Mapping[str, str], cwd: Path
) -> subprocess.Popen[bytes]:
    """Start a page's program in a group of its own, its output and errors into its files."""
    with files.answer.open("wb") as out, files.errors.open("wb") as err:
        return subprocess.Popen(
            argv,
            cwd=cwd,
            env=page_environment(environ, files.ready),
            stdin=subprocess.DEVNULL,
            stdout=out,
            stderr=err,
            start_new_session=True,
        )


def ready_line(files: PageFiles) -> str | None:
    """The first whole line of the ready file, or None while there is none."""
    try:
        said = files.ready.read_text()
    except FileNotFoundError:
        return None
    return said.split("\n", 1)[0] if "\n" in said else None


def awaited(
    proc: subprocess.Popen[bytes], files: PageFiles, wait: float, asked: str
) -> Ready:
    """The page's ready line, within `wait` seconds while the program runs; `asked` is its
    command, as a fault names it."""
    deadline = time.monotonic() + wait
    line = ready_line(files)
    while line is None:
        if proc.poll() is not None:
            raise Unanswered(
                PROGRAM,
                f"{asked} exited {proc.returncode} before its page was ready: "
                f"{errors_of(files)}",
            )
        if time.monotonic() >= deadline:
            stop(proc.pid, proc)
            raise Unanswered(
                PROGRAM, f"{asked} gave no address in {wait} s, and Lem stopped it"
            )
        time.sleep(POLL)
        line = ready_line(files)
    try:
        return decoded(line, Ready, f"{asked} (its ready line)")
    except Unanswered:
        stop(proc.pid, proc)
        raise


def decided(page: Page) -> bool:
    """Whether the page's output holds a whole line: the one line a page prints is its
    decision, just before it exits."""
    files = PageFiles(document=Path(page.document))
    try:
        said = files.answer.read_text(errors="replace")
    except FileNotFoundError:
        return False
    return said.endswith("\n") and bool(said.strip())


def decision[End](page: Page, shape: msgspec.json.Decoder[End]) -> End:
    """The last line of an ended page's output as `shape`; an end with no line is a fault
    with the program's errors."""
    files = PageFiles(document=Path(page.document))
    asked = command(page.kind, files.document)
    lines = files.answer.read_text(errors="replace").strip().splitlines()
    if not lines:
        raise Unanswered(PROGRAM, f"{asked} ended with no decision: {errors_of(files)}")
    return decoded(lines[-1], shape, asked)
