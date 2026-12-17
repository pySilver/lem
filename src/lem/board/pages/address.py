"""The page a board tab shows, as its stream draws it again at each change (`stream.py`).

What a tab shows is set by its address and its cookie (`viewer.py`, `viewer_of`): the route, the
task, the tab, `in`, `key`, `words`, and the owner's preferences in `lem_board`. So the stream's
open names the page's whole address (`at=`, its path and query), which is matched to the route a
request of that page takes, with the stream's own headers, so the cookie and the listener of the
open draw it as the tab's page was drawn. The page is drawn from the kept board at the version its
stamp read, as a request draws it (`source.py`), and read into its parts (`parts.py`).

A page is drawn again when its stamp moved (the version, and the open task's files and tip), and
when the switcher's rows did: a joined computer that comes or goes, another workspace's counts,
and each new answer of a joined computer that is up, so that its rows never show the sign of an
old answer while it answers (`controllers/clock.js`).
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING
from urllib.parse import unquote

from starlette.exceptions import HTTPException
from starlette.requests import Request
from starlette.routing import Match, Route

from lem.board.pages import joined, parts, place, reader, render, source, stamps

if TYPE_CHECKING:
    from starlette.routing import BaseRoute
    from starlette.types import Scope

    from lem.board import watched
    from lem.store.places import Workspace

# The path's parameters that name the workspace, which the page's address and its stream share.
PLACE = ("host", "workspace")


@dataclass(frozen=True, slots=True)
class Seen:
    """A tab's page at one read: its stamp, the switcher's rows it was drawn with, its parts
    (None when they do not compare, which takes the page's refresh), and whether its stamp
    still names what the draw read (`stamps.moved`). A draw that is not settled may hold a
    change that its stamp does not name, and that change may go again with no stamp that
    moved: a line of the server's memory set and taken away between two ticks of the watch.
    So the next poll draws the page again, whatever the stamp."""

    stamp: watched.ViewStamp
    around: str
    drawn: parts.Drawn | None
    settled: bool = True

    @property
    def read(self) -> tuple[watched.ViewStamp, str]:
        """The stamp and the switcher's rows the page was drawn at."""
        return self.stamp, self.around


@dataclass(frozen=True, slots=True)
class Address:
    """The request of a tab's page, and the workspace it shows."""

    request: Request
    space: Workspace

    def seen(self, before: Seen | None = None) -> Seen:
        """The tab's page now: `before` itself while it is settled and neither the version
        nor the switcher's rows moved, else drawn again."""
        stamp = stamps.shown(self.request, self.space.state, self.space)
        around = joined.drawn_rows(self.request)
        if before is not None and before.settled and before.read == (stamp, around):
            return before
        drawn = self.drawn(stamp)
        moved = stamps.moved(self.request, self.space.state, stamp)
        return Seen(stamp=stamp, around=around, drawn=drawn, settled=not moved)

    def drawn(self, stamp: watched.ViewStamp) -> parts.Drawn | None:
        """The parts of the page at the version of `stamp`; None when the page did not draw
        or its parts do not read."""
        try:
            return parts.drawn(page_of(self.request, self.space, stamp))
        except HTTPException, reader.Unpushable:
            return None


def page_of(request: Request, space: Workspace, stamp: watched.ViewStamp) -> str:
    """The whole page of the request at the version of `stamp`, as a request of it draws it;
    `reader.Unpushable` when the server binds no page inputs, and the 404 of `place.py` for a
    workspace taken off the list, whose tab then takes the refresh that shows it."""
    provider = source.provided(request)
    if provider is None:
        raise reader.Unpushable("the board's page inputs are not available")
    place.workspace(request)
    board = source.drawn(request, provider, space, stamp.version)
    return render.section("page.html", board, request, stamp.rendered)


def at(stream: Request, space: Workspace, address: str | None) -> Address | None:
    """The tab's page at `address` (`/HOST/WORKSPACE/...?query`), drawn with the stream's
    headers; None when it names no page of the stream's workspace."""
    scope = scope_of(stream, address or "")
    for route in stream.app.router.routes:
        request = matched(route, scope, stream)
        if request is not None:
            return Address(request=request, space=space)
    return None


def scope_of(stream: Request, address: str) -> Scope:
    """The stream's own scope, at the path and query of `address`, with no state of its own."""
    path, _, query = address.partition("?")
    return {
        **stream.scope,
        "path": unquote(path),
        "raw_path": path.encode(),
        "query_string": query.encode(),
        "path_params": {},
        "state": {},
    }


def matched(route: BaseRoute, scope: Scope, stream: Request) -> Request | None:
    """The request of the board page `route` draws (`source.bound`), when it takes the whole
    of `scope`'s path and names the stream's workspace."""
    if not isinstance(route, Route):
        return None
    if getattr(route.endpoint, "func", None) is not source.endpoint:
        return None
    found, child = route.matches(scope)
    if found is not Match.FULL or not same_place(child, stream):
        return None
    request = Request({**scope, **child})
    request.state.page_route = route.name
    return request


def same_place(child: Scope, stream: Request) -> bool:
    """Whether a matched route's path names the stream's own workspace."""
    named = child.get("path_params", {})
    wanted = {key: stream.path_params.get(key) for key in PLACE}
    return {key: named.get(key) for key in PLACE} == wanted
