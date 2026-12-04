"""Read a session's overlay of a page in Lem's folder of temporary pages, and restore the
session's waiting mark through the agterm transport while that overlay is open.

The mark is the plain `blocked`: no command of Lem's writes another choice of mark now.
"""

import json
import re
import subprocess
from pathlib import Path
from tempfile import gettempdir
from time import monotonic, sleep
from typing import TYPE_CHECKING, NamedTuple

from lem.hooks import agterm_process, raw

if TYPE_CHECKING:
    from collections.abc import Mapping

# The asynchronous rechecks and the limit of one agtermctl call, in seconds, from main.
RECHECKS = (0.5, 1.5, 3, 6)
CALL_LIMIT = 2
# The mark of a session whose page waits for the owner.
ASKING = ("blocked",)
PAGE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,127}")


class Overlay(NamedTuple):
    """One page of Lem's folder shown in the current session, and the session's mark."""

    id: str
    path: str
    status: str | None


def pages(temporary: str) -> Path:
    """Lem's folder of temporary pages, resolved (`cli/temp_pages.py`)."""
    return Path(temporary).resolve() / "lem-ask"


def shown(node: dict, folder: Path) -> Overlay | None:
    """The first overlay of a page of Lem's folder in this session's tree."""
    for overlay in node.get("htmlOverlays") or ():
        path = raw.text(overlay, "file")
        page = raw.text(overlay, "id")
        if not path or not PAGE_ID.fullmatch(page):
            continue
        if Path(path).resolve().parent == folder:
            return Overlay(page, path, node.get("status"))
    return None


class Terminal(NamedTuple):
    """The terminal of the hook's own pane."""

    environ: Mapping[str, str]
    session: str

    def call(self, *words: str) -> str:
        """Run one agtermctl command with a bound, or end the hook on failure."""
        ran = agterm_process.run(
            self.environ, words, window=True, stdin="", timeout=CALL_LIMIT
        )
        ran.check_returncode()
        return ran.stdout

    def current(self, folder: Path) -> Overlay | None:
        """The first page of Lem's folder that this session's tree shows."""
        tree = json.loads(self.call("tree", "--json"))["result"]["tree"]
        spaces = tree["workspaces"]
        sessions = (node for space in spaces for node in space.get("sessions") or ())
        node = next(
            (
                one
                for one in sessions
                if one["id"].casefold() == self.session.casefold()
            ),
            None,
        )
        return shown(node, folder) if node else None

    def mark(self, words: tuple[str, ...]) -> None:
        """Restore the waiting mark, with auto-reset on the owner's next visit."""
        pane = self.environ.get("AGTERM_PANE_ID")
        target = ("--pane-id", pane) if pane else ()
        self.call(
            "session",
            "status",
            *words,
            "--auto-reset",
            "--target",
            self.session,
            *target,
        )


def restore(environ: Mapping[str, str], session: str) -> None:
    """An agterm failure ends the courtesy silently."""
    try:
        restore_open(environ, session)
    except OSError, ValueError, subprocess.SubprocessError:
        return


def restore_open(environ: Mapping[str, str], session: str) -> None:
    """Start a recheck only for a page of Lem's folder that the session shows."""
    terminal = Terminal(agterm_process.ask_environment(environ), session)
    folder = pages(gettempdir())
    pending = terminal.current(folder)
    if pending is not None:
        recheck(terminal, folder, pending.id)


def recheck(terminal: Terminal, folder: Path, page: str) -> None:
    """Restore only this page's mark, and only until its overlay closes."""
    started = monotonic()
    for offset in RECHECKS:
        sleep(max(0, started + offset - monotonic()))
        pending = terminal.current(folder)
        if pending is None or pending.id != page:
            return
        if pending.status != ASKING[0]:
            terminal.mark(ASKING)
