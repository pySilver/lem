"""A task's files as they are: an HTML page of the task's folder for the panel's sandboxed frame,
and a picture of its `media/` folder for a document that shows it (`Handler.raw` and
`Handler.media` on `main`).

A path is a file inside the task's folder with no hidden part, which resolves inside it; anything
else is not found. A page goes under a sandbox of its own, so that opened alone it runs as no
page of the board's origin; a link that opens a tab of its own may leave it. An explainer page
(`panel/explainers.name_of`) whose fold "Markdown for agents" carries no look of its own is
served with that look added (`fold_look.py`); every other page goes as stored. A picture is a PNG,
JPEG, GIF or WebP whose extension and first bytes are the same format (`artifacts.image_type`
on `main`): an SVG, which can carry a script, and a text with a picture's name are not found.
"""

from http import HTTPStatus
from pathlib import Path
from types import MappingProxyType
from typing import TYPE_CHECKING

from starlette.responses import PlainTextResponse, Response

from lem.board import fold_look, taskfile_read
from lem.board.pages import place
from lem.board.views.panel import explainers
from lem.model.task.pictures import HEAD, image_type

if TYPE_CHECKING:
    from starlette.requests import Request

PAGES = (".html", ".htm")
SANDBOX = "sandbox allow-scripts allow-popups allow-popups-to-escape-sandbox"
NOT_FOUND = "Not found."
PICTURE = MappingProxyType(
    {
        "Cache-Control": "no-cache",
        "Content-Security-Policy": "default-src 'none'; sandbox",
    }
)


def read(request: Request, *, picture: bool = False) -> bytes | None:
    """Read the requested file below the workspace's state folder."""
    space = place.workspace(request)
    slug = request.path_params["slug"]
    return taskfile_read.read(
        space.state, slug, request.path_params["path"], media=picture
    )


async def raw(request: Request) -> Response:
    """An HTML page of the task's folder, under a sandbox of its own; an explainer page with
    the look of its fold."""
    path = request.path_params["path"]
    suffix = Path(path).suffix.lower()
    body = read(request) if suffix in PAGES else None
    if body is None:
        return PlainTextResponse(NOT_FOUND, status_code=HTTPStatus.NOT_FOUND)
    if explainers.name_of(path) is not None:
        body = fold_look.served(body)
    headers = {"Content-Security-Policy": SANDBOX, "Cache-Control": "no-store"}
    return Response(body, media_type="text/html", headers=headers)


async def media(request: Request) -> Response:
    """A picture of the task's media folder."""
    body = read(request, picture=True) or b""
    name = request.path_params["path"]
    kind = image_type(name, body[:HEAD])
    if kind is None:
        said = (
            "Not found: the board shows only a PNG, JPEG, GIF or WebP picture from a "
            "task's media folder."
        )
        return PlainTextResponse(said, status_code=HTTPStatus.NOT_FOUND)
    return Response(body, media_type=kind, headers=PICTURE)
