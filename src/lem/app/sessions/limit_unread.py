"""Whether the wake line of the plan limit, `lem: SLUG limit`, still waits unread in the mailbox
of a session that waits for the limit (`Listed.wake_unread` of `lem session list`), so that the
board's chip names the session in place of a next try that sends nothing (`marks.limit`).

It reads only for a session that waits for the plan limit and has a `tried` act after the 429 it
waits with. The board's server sends no second line while the line of an earlier try still waits
in the mailbox of the pane the session's open names (`limit_step.delivered`), and keeps the try on
record all the same; so the line is unread while it waits there, with no age. The read is the one
`unheard.unheard_of` makes for a wake: `Terminal.waiting` with the pane the list already read, in
the pane the open names now (`seen.side_of`). A read that fails counts as not unread, and the chip
shows the next try then. A line that left the mailbox with no turn after it (a parked Claude Code
process, `unheard.taken`) counts as taken.
"""

from typing import TYPE_CHECKING

from lem.app.sessions import log
from lem.app.sessions.acts import Tried
from lem.kernel.errors import Fault, Refusal
from lem.model.owner import limit_record

if TYPE_CHECKING:
    from datetime import datetime

    from lem.app.sessions.acts import Act, Open
    from lem.app.sessions.here import Here
    from lem.app.sessions.listing import Listed
    from lem.app.sessions.seen import Seen


def unread(
    here: Here,
    shown: Seen,
    opened: Open,
    acts: tuple[Act, ...],
    listed: Listed,
) -> bool:
    """Whether the wake line of the task of `listed` waits in the mailbox of `opened`, the
    session that carries it, after a try of the wait that began at `listed.waits`, the 429 it
    waits with; False when it does not wait, when no try came after that 429, when the terminal
    does not list the session, or when the read fails. `shown` is the list's read of the
    terminal, and `acts` the task's acts as the list read them."""
    waits = listed.waits
    if waits is None or not tried_since(acts, opened.session, waits):
        return False
    pane = shown.pane(opened.session)
    if pane is None:
        return False
    line = limit_record.LINE.format(task=listed.task)
    side = shown.side(opened)
    try:
        return here.ports.terminal.waiting(opened.session, line, side, seen=pane)
    except Fault, Refusal:
        return False


def tried_since(acts: tuple[Act, ...], session: str, waits: datetime) -> bool:
    """Whether Lem tried the wake line in the session `session` after the 429 at `waits`."""
    named = log.of_session(acts, session)
    tries = (act for act in named if isinstance(act, Tried))
    return any(act.at > waits for act in tries)
