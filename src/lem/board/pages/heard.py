"""The lines of an open that wait, as the board server keeps them from one tick to the next
(`docs/plans/2026-12-13-shape-question-waits-on-the-board.md`, task 3; the record is
`records/open_lines.py`, the look `app/owner/line_looks.py`).

The files of `lines/` are read at every tick, as the records are, so that a file an open removed
takes its row off at the next tick. The read of every window that says which lines show (`Heard`)
is made with the terminal's other live facts (`snapshot.capture`, once in `kept.REFRESH_SECONDS`)
and only while a line is on record; between two such reads the lines are judged by the read kept
(`snapshot.with_files`). A line written after that read is of a session not yet read: it shows,
named as its record keeps it, until the next read judges it, as a line shows when agterm gives no
list (decision 10). A workspace of example tasks has no line.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.app.owner import line_looks
from lem.board.views.gather import DEMO
from lem.kernel import clock
from lem.store import open_lines

if TYPE_CHECKING:
    from datetime import datetime

    from lem.app.sessions.here import Here
    from lem.records.open_lines import PaneLines


@dataclass(frozen=True, kw_only=True, slots=True)
class Heard:
    """The read of every window that judges the lines: each session by its id in capitals
    (None when agterm gave no list), and the moment just before it was asked (None while no
    read was made, as when no line was on record at the last read of the live facts)."""

    sessions: line_looks.Sessions = None
    at: datetime | None = None


def files(here: Here) -> open_lines.Read:
    """Every pane's lines on record in the workspace of `here`, none in a workspace of example
    tasks."""
    state = here.where.state
    if (state / DEMO).is_file():
        return open_lines.Read()
    return open_lines.every(state)


def heard_of(here: Here, read: open_lines.Read) -> Heard:
    """The read of every window, made only when a line is on record."""
    if not read.panes:
        return Heard()
    at = clock.now()
    return Heard(sessions=line_looks.sessions_of(here.ports.terminal), at=at)


def name_of(pane: PaneLines, heard: Heard) -> str | None:
    """The name the rows of the pane give its session while they show, None while they do
    not: as the read `heard` judges it, or as the record keeps it for a pane whose newest line
    came after that read."""
    newest = pane.since()
    if heard.at is None or (newest is not None and newest > heard.at):
        return line_looks.name_of(pane, None)
    return line_looks.name_of(pane, heard.sessions)


def judged(read: open_lines.Read, heard: Heard) -> line_looks.Lines:
    """The lines of `read` that show by the read `heard`, oldest first, and the warning of
    each file that does not read."""
    found: list[line_looks.LineWaits] = []
    for pane in read.panes:
        name = name_of(pane, heard)
        if name is not None:
            found.extend(line_looks.waits_of(pane, line, name) for line in pane.lines)
    waiting = tuple(sorted(found, key=lambda one: one.at))
    return line_looks.Lines(waiting=waiting, unread=read.unread)


def said(lines: line_looks.Lines) -> str:
    """The words of the lines that show, with the session's name each shows, and of the files
    that do not read, for the board's version: none with neither."""
    if not lines.waiting and not lines.unread:
        return ""
    return repr((lines.waiting, lines.unread))
