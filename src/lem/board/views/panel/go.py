"""The click that goes to a task's session (the board's first act, `acts/session.py`), on a row of
Waits for you and on a task's header: on a page of this Mac to its live session, or to one it
opens first when none carries it; through the tailnet door only the open of a session the task
lacks, at the Mac; on a page a joined board relays to this Mac, to that machine's session."""

from typing import TYPE_CHECKING
from urllib.parse import quote

from lem.board.inputs.names import task_href
from lem.board.inputs.ways import Go
from lem.board.views import sessions
from lem.board.views.panel import opening

if TYPE_CHECKING:
    from lem.board.views.world import Seen, World

OPEN = "Open the session"
AT_THE_MAC = "Open a session at the Mac"


def go_of(world: World, seen: Seen) -> Go | None:
    """The click that goes to the task's session: on a page of this Mac to its live session, or
    to one it opens first when none carries it (`opening.opens`); through the tailnet door only
    the open of a session the task lacks, at the Mac; on a page a joined board relays to this
    Mac, to that machine's live session. None where the click would do nothing."""
    viewer = world.viewer
    live = sessions.live_id(seen.acts, seen.session)
    if viewer.relayed:
        if not viewer.local or live is None:
            return None
        named = quote(live, safe="")
        return Go(to=f"{viewer.base}/agterm/{named}", label=OPEN)
    to = f"{task_href(viewer.base, seen.record.task.slug)}/session"
    opens = opening.opens(world, seen)
    if viewer.local and (live is not None or opens):
        return Go(to=to, label=OPEN)
    if viewer.door and opens:
        return Go(to=to, label=AT_THE_MAC)
    return None
