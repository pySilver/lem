"""The viewer of a page, from the route, listener and cookie of its request."""

from datetime import UTC
from typing import TYPE_CHECKING, get_args

from lem.board import prefs
from lem.board.inputs.layout import Viewer
from lem.board.inputs.text import View
from lem.board.pages.place import base_of
from lem.board.views import ask, world
from lem.board.views.artifacts.addresses import LIST_KEY, LIST_VALUE
from lem.kernel import clock

if TYPE_CHECKING:
    from starlette.requests import Request

    from lem.store.places import Workspace

VIEWS: tuple[View, ...] = get_args(View.__value__)


def viewer_of(request: Request) -> Viewer:
    """The view under the panel and the task, tab and file it opens, and whether the tab
    Artifacts opens its fold "All files" (`artifacts/addresses.py`, `list_href`)."""
    who = prefs.asker_of(request)
    route = request.state.page_route
    path = request.path_params
    under = request.query_params.get("in") if "slug" in path else route
    return Viewer(
        host=path["host"],
        workspace=path["workspace"],
        base=base_of(request),
        view=next((view for view in VIEWS if view == under), "tasks"),
        task=path.get("slug"),
        tab="artifacts" if route == "artifact" else route,
        path=file_of(path.get("path")),
        all_files=request.query_params.get(LIST_KEY) == LIST_VALUE,
        local=who.local,
        relayed=who.relayed,
        door=who.door,
        native=who.native,
        folded=who.prefs.folded,
        rail=who.prefs.rail,
        full=who.prefs.full,
        width=who.prefs.pw,
        head_open=who.prefs.head,
        side_width=who.prefs.sw,
        shelves_open=who.prefs.opened,
        shelves_shut=who.prefs.shut,
    )


def file_of(named: str | None) -> str | None:
    """The file an address of the tab Artifacts names, without the slash that ends it
    (`artifacts/addresses.py`, `tab_href`, ends each file's address in one so that Turbo visits
    it)."""
    return named.removesuffix("/") if named else None


def asking(
    request: Request, space: Workspace, base: str | None, version: str
) -> ask.Ask:
    """The place and viewer of a workspace at this request."""
    checkout = space.checkout
    now = clock.now().astimezone()
    return ask.Ask(
        viewer=viewer_of(request),
        clock=world.Clock(now=now, zone=now.tzinfo or UTC),
        version=version,
        place=world.Place(
            repo=checkout.name, base=base or "the base branch", path=str(checkout)
        ),
        home=request.app.state.home,
    )
