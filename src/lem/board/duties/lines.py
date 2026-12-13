"""A duty of the board server: the removal of a gone pane's lines of an open, at each tick
(`docs/plans/2026-12-13-shape-question-waits-on-the-board.md`, task 2 and decision 13).

A line of an open waits in the file of its pane (`store/open_lines.py`) until the open, an `--off`
or the next `place` of that pane takes it off. When the session closes first, nothing of the
session takes it off, and nothing asks the owner again (criterion 5, case 4): this duty removes
the file of each pane that agterm lists in no open window of this Mac. It reads every window
itself, at its own tick, never a list a page keeps, and only when a line is on record, so a
workspace with none pays no read.

A file goes only when agterm listed no such pane, its session or the pane that holds its token,
and the newest line of the file is older than the moment of that read: a line written after the
read is of a pane the read could not see, and waits for the next tick. A read that gives no list
removes nothing, and says so as every duty that reads the sessions does (`seen.Unlisted`): the
next tick reads again. A pane that agterm lists with no agent in it keeps its file: its line does
not show (`app/owner/line_looks.py`), and the session-start hook of a conversation that starts
there takes it off (`hooks/open_lines.py`), unless that conversation is the one that asked it,
resumed. A file that does not read stays; the next write of its pane replaces it.
"""

from typing import TYPE_CHECKING

from lem.app.owner import line_looks
from lem.app.sessions import seen
from lem.kernel import clock
from lem.ports.terminal import Unreadable
from lem.store import open_lines

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import datetime
    from pathlib import Path

    from lem.board.duties.context import Duty
    from lem.ports.terminal import Held
    from lem.records.open_lines import PaneLines


def tick(duty: Duty) -> None:
    """Remove the file of each pane agterm lists in no window, when its newest line is older
    than the read; refused, removing nothing, when agterm gives no list."""
    state = duty.state
    panes = open_lines.every(state).panes
    if not panes:
        return
    moment = clock.now()
    sessions = sessions_now(duty)
    for pane in panes:
        if not listed(pane, sessions) and removed(state, pane, moment):
            duty.say(
                f"the lines of an open of the gone session {pane.session} "
                f"(pane {pane.pane}) are taken off the board"
            )


def sessions_now(duty: Duty) -> dict[str, Held]:
    """Each session of every window of this Mac now, by its id in capitals; refused when
    agterm gives no list."""
    found = duty.here.ports.terminal.held()
    if isinstance(found, Unreadable):
        raise seen.Unlisted(found.why)
    return line_looks.keyed(found)


def listed(pane: PaneLines, sessions: Mapping[str, Held]) -> bool:
    """Whether agterm lists the session of `pane` with a pane that holds its token."""
    held = sessions.get(pane.session.upper())
    return held is not None and pane.pane in held.tokens


def removed(state: Path, pane: PaneLines, moment: datetime) -> bool:
    """Remove the file of the pane `pane` when its newest line, read again now, is older than
    `moment`; whether it went."""
    again = open_lines.read(state, pane.session, pane.pane)
    if again is None:
        return False
    newest = again.since()
    if newest is not None and newest >= moment:
        return False
    return open_lines.remove(state, pane.session, pane.pane)
