"""The view of one explainer page of a task over the whole board,
`/HOST/WORKSPACE/tasks/SLUG/explainer/NAME`: the address the card Explainers of the task's
Overview opens, and the one each question and Inbox message links to
(`model/task/explainer_address.py`), so it opens alone too, at the Mac and through the door
(task 6 of `docs/plans/2026-12-07-explainer-at-each-approval.md`). What it shows is
`views/explainer_view.py`'s; a NAME that is no explainer page, or a page that is not there, is
not found.
"""

from http import HTTPStatus
from typing import TYPE_CHECKING

from starlette.responses import HTMLResponse, PlainTextResponse, Response

from lem.board import taskfile_read
from lem.board.pages import place, render
from lem.board.taskfiles import NOT_FOUND
from lem.board.views import explainer_view

if TYPE_CHECKING:
    from starlette.requests import Request


def explainer(request: Request) -> Response:
    """The view of the explainer page the address names, or not found."""
    space = place.workspace(request)
    asked = explainer_view.Asked(
        base=place.base_of(request),
        slug=request.path_params["slug"],
        name=request.path_params["path"],
        under=request.query_params.get("in"),
    )
    path = explainer_view.relative(asked.name)
    body = taskfile_read.read(space.state, asked.slug, path) if path else None
    shown = None if body is None else explainer_view.view_of(space.state, asked, body)
    if shown is None:
        return PlainTextResponse(NOT_FOUND, status_code=HTTPStatus.NOT_FOUND)
    return HTMLResponse(
        render.section("explainer.html", shown, request), headers=render.HEADERS
    )
