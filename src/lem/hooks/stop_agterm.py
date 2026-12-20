"""Restore a session's waiting mark through the agterm transport while a page of `lem ask page`
waits for the owner over it, or a line of its own waits in its terminal.

`lem ask page` marks the session `blocked` when its page opens, and writes the page's small file
under the session's agterm id (`page_mark.py`). At the end of a turn the other hooks set the mark
`active` again; so while that page's process runs, this hook reads the session's mark in agterm's
tree a few times and sets `blocked` again where it is not. With no page, a line of this session,
pane and conversation (`stop_line.py`) does the same, read again at each recheck: it sets the
mark only over `active` or `completed`, and an `idle` mark, the owner's visit, ends it. With
neither, or once the page's process ended or the line left, it calls nothing.
"""

import json
import subprocess
from tempfile import gettempdir
from time import monotonic, sleep
from typing import TYPE_CHECKING, NamedTuple

from lem.hooks import agterm_process, page_mark, stop_line

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping
    from pathlib import Path

# The asynchronous rechecks and the limit of one agtermctl call, in seconds, from main.
RECHECKS = (0.5, 1.5, 3, 6)
CALL_LIMIT = 2
# The mark of a session whose page or line waits for the owner.
ASKING = "blocked"
# The marks the other Stop hooks set, which a line's mark replaces, and the mark of the owner's
# visit, which ends the line's rechecks.
OVER = ("active", "completed")
VISITED = "idle"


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

    def status(self) -> str | None:
        """The session's mark in agterm's tree, or None when the tree does not hold it."""
        tree = json.loads(self.call("tree", "--json"))["result"]["tree"]
        sessions = (
            node for space in tree["workspaces"] for node in space.get("sessions") or ()
        )
        wanted = self.session.casefold()
        found = (one for one in sessions if one["id"].casefold() == wanted)
        return next(found, {}).get("status")

    def mark(self) -> None:
        """Restore the waiting mark, with auto-reset on the owner's next visit."""
        pane = self.environ.get("AGTERM_PANE_ID")
        target = ("--pane-id", pane) if pane else ()
        self.call(
            "session",
            "status",
            ASKING,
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
    """Start the rechecks while a page of `lem ask page` runs over this session, else while a
    line of its own waits."""
    marker = page_mark.path(gettempdir(), session)
    if marker is not None and page_mark.running(marker):
        recheck(Terminal(agterm_process.ask_environment(environ), session), marker)
        return
    owner = stop_line.owner_of(environ)
    if owner is not None and owner.waits():
        terminal = Terminal(agterm_process.ask_environment(environ), session)
        recheck_line(terminal, owner)


def paced() -> Iterator[float]:
    """Wait until each offset of `RECHECKS` from the first step, then yield it."""
    started = monotonic()
    for offset in RECHECKS:
        sleep(max(0, started + offset - monotonic()))
        yield offset


def recheck(terminal: Terminal, marker: Path) -> None:
    """Restore the mark while the page's process runs, and stop at its end."""
    for _ in paced():
        if not page_mark.running(marker):
            return
        if terminal.status() != ASKING:
            terminal.mark()


def recheck_line(terminal: Terminal, owner: stop_line.Owner) -> None:
    """Restore the mark over `active` or `completed` while the line waits; stop at its end and
    at an `idle` mark."""
    for _ in paced():
        if not owner.waits():
            return
        status = terminal.status()
        if status == VISITED:
            return
        if status in OVER:
            terminal.mark()
