"""The addresses of the board's pages, its stream and its installed files.

`WORKSPACE/new` was the page of a new task; a tab or the browser's history may still hold it, so
it goes to the Tasks view with the New task overlay open.
"""

from http import HTTPStatus
from typing import TYPE_CHECKING

from starlette.responses import RedirectResponse
from starlette.routing import Mount, Route

from lem.board import stream
from lem.board.acts.back import base_of
from lem.board.pages import assets, source

if TYPE_CHECKING:
    from starlette.requests import Request

WORKSPACE = "/{host}/{workspace}"
TASK = f"{WORKSPACE}/tasks/{{slug}}"
VIEWS = ("waits", "backlog", "activity", "done")
TABS = (
    "overview",
    "criteria",
    "checks",
    "timeline",
    "artifacts",
    "merge",
    "park",
    "drop",
)

VIEW_ROUTES = tuple(source.route(WORKSPACE, name) for name in VIEWS)
TAB_ROUTES = tuple(source.route(TASK, tab) for tab in TABS)


def new_task(request: Request) -> RedirectResponse:
    """The Tasks view with the New task overlay open."""
    return RedirectResponse(f"{base_of(request)}/?new=open", HTTPStatus.SEE_OTHER)


ROUTES = (
    source.bound("/", "workspaces"),
    Route("/{host}/assets/{path:path}", assets.on_host, name="host-asset"),
    source.bound(f"{WORKSPACE}/", "tasks"),
    Route(f"{WORKSPACE}/stream", stream.endpoint, name="stream"),
    Mount("/assets", app=assets.FILES, name="assets"),
    *VIEW_ROUTES,
    Route(f"{WORKSPACE}/new", new_task, name="new"),
    source.bound(TASK, "overview"),
    *TAB_ROUTES,
    source.bound(f"{TASK}/artifacts/{{path:path}}", "artifact"),
    source.bound(f"{TASK}/card/{{page}}", "card"),
)

# After the concrete routes of every table, before the server's general 404.
FALLBACK_ROUTES = (source.bound(f"{TASK}/{{unknown_tab}}", "overview"),)
