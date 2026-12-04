"""Restore a session's waiting mark through the agterm transport while a page of `lem ask page`
waits for the owner over it.

`lem ask page` marks the session `blocked` when its page opens, and writes the page's small file
under the session's agterm id (`page_mark.py`). At the end of a turn the other hooks set the mark
`active` again; so while that page's process runs, this hook reads the session's mark in agterm's
tree a few times and sets `blocked` again where it is not. With no such file, or once the page's
process ended, it calls nothing.
"""

import json
import subprocess
from tempfile import gettempdir
from time import monotonic, sleep
from typing import TYPE_CHECKING, NamedTuple

from lem.hooks import agterm_process, page_mark

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

# The asynchronous rechecks and the limit of one agtermctl call, in seconds, from main.
RECHECKS = (0.5, 1.5, 3, 6)
CALL_LIMIT = 2
# The mark of a session whose page waits for the owner.
ASKING = "blocked"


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
    """Start the rechecks only while a page of `lem ask page` runs over this session."""
    marker = page_mark.path(gettempdir(), session)
    if marker is None or not page_mark.running(marker):
        return
    recheck(Terminal(agterm_process.ask_environment(environ), session), marker)


def recheck(terminal: Terminal, marker: Path) -> None:
    """Restore the mark while the page's process runs, and stop at its end."""
    started = monotonic()
    for offset in RECHECKS:
        sleep(max(0, started + offset - monotonic()))
        if not page_mark.running(marker):
            return
        if terminal.status() != ASKING:
            terminal.mark()
