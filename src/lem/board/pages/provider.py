"""The typed pages of the server, drawn from the board it keeps of each workspace.

A whole page draws its view, its panel and its switcher; a request of the task frame
(`Turbo-Frame: task`) draws the panel alone, as `fragment.html` shows nothing else, so it asks
no peer and counts no workspace.
"""

from typing import TYPE_CHECKING
from urllib.parse import parse_qs

from lem.board.pages import joined, live, spaces, workspace
from lem.board.views import pages
from lem.board.views.backlog.wanted import wanted
from lem.board.views.panel import confirm, opened
from lem.kernel import clock

if TYPE_CHECKING:
    from starlette.requests import Request

    from lem.board.inputs.page import Page
    from lem.board.inputs.switcher import Switcher, Workspaces
    from lem.board.views.world import World
    from lem.store.places import Workspace

FRAME = "task"


def inputs(
    request: Request, space: Workspace | None, version: str
) -> Page | Workspaces:
    """Draw the route from the workspace's kept board, at the version its stamp read."""
    if space is None:
        state = request.app.state
        return spaces.index(
            joined.combined(request, joined.local_rows(request)),
            state.facts.host,
            now=clock.now(),
            problem=joined.peer_problem(request),
        )
    found = workspace.for_page(request, space)
    drawn = workspace.read(request, found, version)
    switcher = None if framed(request, drawn) else switcher_of(request, drawn)
    query = request.query_params
    return pages.page(
        joined.with_addons(request, space, drawn),
        wanted(parse_qs(str(query))),
        live.note_of(query.get("note"), space.checkout, drawn.viewer.task),
        selection(request, found.found.settings.state.keep_days),
        switcher=switcher,
    )


def framed(request: Request, drawn: World) -> bool:
    """Whether the request draws the task frame alone, as `render.page` does."""
    frame = request.headers.get("turbo-frame") == FRAME
    return frame and not drawn.viewer.native


def switcher_of(request: Request, drawn: World) -> Switcher | None:
    """The switcher of a whole page: this workspace's own counts, the other workspaces' as
    the watch kept them, and the joined computers' rows."""
    rows = joined.combined(request, joined.local_rows(request, spaces.current(drawn)))
    return spaces.menu(
        rows,
        drawn.viewer.workspace,
        drawn.viewer.host,
        now=drawn.clock.now,
        joined=joined.has_peers(request),
    )


def selection(request: Request, days: int) -> opened.Opened:
    """The task step and answer fields named by this request."""
    query = request.query_params
    words = query.get("words", "")
    asked = confirm.Asked(key=query.get("key"), words=words)
    return opened.Opened(
        page=request.path_params.get("page"), asked=asked, keep_days=days
    )
