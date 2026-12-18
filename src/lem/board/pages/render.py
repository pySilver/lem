"""Render typed board inputs with Jinja and fail on a missing field."""

from http import HTTPStatus
from types import MappingProxyType
from typing import TYPE_CHECKING

import jinja2
from starlette.responses import HTMLResponse, RedirectResponse, Response

from lem.app.update import installs
from lem.board.inputs.names import task_href
from lem.board.inputs.page import TaskFrame
from lem.board.inputs.switcher import Workspaces
from lem.board.pages import printing

if TYPE_CHECKING:
    import msgspec
    from starlette.requests import Request

    from lem.board.facts import Install
    from lem.board.inputs.page import Page

ENV = jinja2.Environment(
    loader=jinja2.PackageLoader("lem.board", "templates"),
    autoescape=True,
    undefined=jinja2.StrictUndefined,
    trim_blocks=True,
    lstrip_blocks=True,
)
ENV.filters.update(
    address=printing.address,
    inline=printing.inline,
    milliseconds=printing.milliseconds,
    task_address=task_href,
)
SYMBOLS = printing.icons()
HEADERS = MappingProxyType(
    {
        "Cache-Control": "no-store",
        "Vary": "Turbo-Frame",
        "Referrer-Policy": "same-origin",
        "X-Content-Type-Options": "nosniff",
    }
)


def build_of(request: Request) -> str:
    """The install of the server that draws the page of `request`, as each asset address of
    the page names it (`assets.html`, `head`).

    A page loads its script and its styles once, and a refresh of its stream morphs the markup
    of a later server into it. Turbo reloads the whole page only when the head's elements
    marked `data-turbo-track="reload"` differ, so an address that names no install keeps the
    old script under the new markup: on 2026-12-17 the Update button of 0.4.34 had no
    controller on a page of 0.4.33, and a click did nothing. The commit moves with each build
    of `main` at one version, the stamp with each edit of a checkout."""
    install: Install = request.app.state.facts.install
    made = install.commit or install.stamp
    return install.version if made is None else f"{install.version}-{made}"


def section(
    name: str, board: msgspec.Struct, request: Request, rendered: str = ""
) -> str:
    """The HTML of one template and its input, drawn by the server of `request`, with the
    longest the server's read of the installs may take, which the update overlay waits for."""
    return ENV.get_template(name).render(
        board=board,
        symbols=SYMBOLS,
        rendered=rendered,
        build=build_of(request),
        update_wait=installs.WAIT,
    )


def page(
    board: Page | TaskFrame | Workspaces, request: Request, *, rendered: str = ""
) -> Response:
    """A workspace page, its task frame alone, or the workspace index."""
    if isinstance(board, Workspaces):
        return workspaces(board, request)
    name = "fragment.html" if isinstance(board, TaskFrame) else "page.html"
    status = HTTPStatus.OK
    if board.panel and board.panel.missing and not board.panel.missing.found:
        status = HTTPStatus.NOT_FOUND
    return HTMLResponse(
        section(name, board, request, rendered), status_code=status, headers=HEADERS
    )


def workspaces(board: Workspaces, request: Request) -> Response:
    """Take the owner straight to the only workspace when it has an address and is all the
    page holds: a joined machine keeps the list, also one that shows only its line, and the
    workspace of a machine that does not answer has no address."""
    boxes = [box for machine in board.machines for box in machine.boxes]
    lone = len(board.machines) == 1 and len(boxes) == 1
    if lone and boxes[0].href:
        return RedirectResponse(
            printing.address(boxes[0].href), status_code=HTTPStatus.FOUND
        )
    return HTMLResponse(section("workspaces.html", board, request), headers=HEADERS)
