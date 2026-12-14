"""The board's workspace rows and the add-ons that contribute to a page."""

from dataclasses import replace
from typing import TYPE_CHECKING

import anyio

if TYPE_CHECKING:
    from starlette.requests import Request

    from lem.board import counts
    from lem.board.views import world

HOP = "Lem-Hop"
# The problem line of the Inbox look at Lem's home folder, which every workspace's page shows, as
# it shows the pass's own (`*`): the name `addons/inbox/schedule.HOME` reports it under.
HOME_LOOK = "~"


def local_rows(request: Request, current: counts.Row | None = None) -> counts.Rows:
    """The local rows, with the open page's own counts in its switcher."""
    state = request.app.state
    return state.counts.rows(state.home, state.facts.host, current=current)


def combined(request: Request, own: counts.Rows) -> counts.Rows:
    """The rows with each joined computer's last answer, read on the event loop from the
    page's worker thread; no peer is asked, and nothing waits for one."""
    return anyio.from_thread.run_sync(request.app.state.peer_spaces, request, own)


def drawn_rows(request: Request) -> str:
    """The switcher's rows as a page draws them, each with the moment of its joined computer's
    last answer: a change of them draws a tab's page again (`address.py`). So each new answer
    of a computer that is up reaches the tab before the browser's clock shows the sign of an
    old answer (`controllers/clock.js`), and one that stopped answering moves nothing, so its
    sign comes with no push."""
    return repr(combined(request, local_rows(request)))


def has_peers(request: Request) -> bool:
    """A relay or a loaded peer table identifies a joined board, even with no peer rows."""
    registry = getattr(request.app.state, "peer_registry", None)
    return HOP in request.headers or bool(
        registry and not registry.trouble and registry.known
    )


def peer_problem(request: Request) -> str | None:
    """The local peer table's last failure, for a direct request only."""
    if HOP in request.headers:
        return None
    registry = getattr(request.app.state, "peer_registry", None)
    return registry.trouble if registry else None


def with_addons(request: Request, drawn: world.World) -> world.World:
    """The workspace problems of the add-ons: the peers', the Inbox pass's, its home look's and
    the workspace's own."""
    state = request.app.state
    problems = getattr(state, "inbox_problems", {})
    lines = (
        peer_problem(request),
        problems.get("*"),
        problems.get(HOME_LOOK),
        problems.get(drawn.viewer.workspace),
    )
    return replace(
        drawn,
        problems=(*drawn.problems, *(line for line in lines if line)),
    )
