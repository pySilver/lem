"""Clear lines of an open whose pane closed before the session could take them off
(`store/open_lines.py`). Only a workspace with lines needs a fresh read of every agterm window
on this Mac.

Remove a file only if no pane, session or token holder matches and its newest line predates the
read. A newer line may belong to a pane the read missed. Keep unreadable files and retry an
incomplete window list next tick. A listed pane without an agent keeps its hidden line until a
new conversation starts there (`hooks/open_lines.py`).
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
