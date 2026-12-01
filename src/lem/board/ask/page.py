"""The card's saved HTML, with this Lem's question runtime (`runtime.py`) and the board's content
policy."""

from http import HTTPStatus
from typing import TYPE_CHECKING

from starlette.responses import RedirectResponse, Response

from lem.app.asking import saved
from lem.board.ask import csp, runtime, where
from lem.kernel import files

if TYPE_CHECKING:
    from starlette.requests import Request


def endpoint(request: Request) -> Response:
    """Give the same page as the overlay, or the headers its scripts can see."""
    folder, page, asked = where.located(request)
    if not request.url.path.endswith("/"):
        return redirected(request)
    try:
        body = runtime.served(saved.html(folder, page, asked.digest))
    except FileNotFoundError:
        return Response(status_code=HTTPStatus.NOT_FOUND)
    return Response(
        b"" if request.method == "HEAD" else body,
        headers=headers_for(body),
        media_type="text/html",
    )


def headers_for(body: bytes) -> dict[str, str]:
    """Bind the browser's cache and script policy to the page served: the verified page, with
    this Lem's runtime (`runtime.py`)."""
    etag = f'"{files.digest(body)}"'
    return {
        "Content-Security-Policy": csp.policy(body),
        "Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff",
        "Content-Length": str(len(body)),
        "ETag": etag,
    }


def redirected(request: Request) -> RedirectResponse:
    """Keep the card's canonical path and its query."""
    url = request.url
    path = f"{url.path}/"
    query = f"?{url.query}" if url.query else ""
    return RedirectResponse(path + query, status_code=HTTPStatus.FOUND)
