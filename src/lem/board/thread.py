"""The board's own address of a task's thread in the owner's Inbox, `/HOST/WORKSPACE/inbox/SLUG`:
the link of the one line a session shows when a question of its task goes to the Inbox only
(`model/owner/inbox_line.py`; `docs/plans/2026-12-05-one-question-one-place.md`, task 3).

The command writes the line when the wait begins, before the board's server sends its message:
the Inbox gives a thread its id only with its first message. So the address finds the thread at
each visit, and goes there at the address the viewer reaches (`views/thread_why.py`), or answers
a short page that says why it cannot: a page at the Mac goes to the Inbox's own address, and a
page through the door to its tailnet address. A read a joined board relays gets a short page with
the thread's tailnet address as its button, and no redirect: the relay drops a `Location` off its
own origin, and the owner would see a blank page.
"""

from http import HTTPStatus
from typing import TYPE_CHECKING

from starlette.exceptions import HTTPException
from starlette.responses import HTMLResponse, RedirectResponse, Response

from lem.board.inputs.thread import Thread
from lem.board.pages import place, render, workspace
from lem.board.views.thread_why import CLOSED, Why, linked
from lem.store import places

if TYPE_CHECKING:
    from starlette.requests import Request


def thread(request: Request) -> Response:
    """Go to the task's thread in the owner's Inbox, or say why not."""
    request.state.page_route = "overview"
    try:
        space = place.workspace(request)
    except HTTPException as refused:
        return page(request, Why(CLOSED, refused.detail), "/", refused.status_code)
    return answered(request, space, request.path_params["slug"])


def answered(request: Request, space: places.Workspace, slug: str) -> Response:
    """The thread of task `slug` of the workspace `space`, or the short page of why not."""
    board = place.base_of(request)
    if not places.task_folder(space.state, slug).joinpath("task.json").is_file():
        unknown = Why("No such task", f"No task {slug} is on this board.")
        return page(request, unknown, f"{board}/", HTTPStatus.NOT_FOUND)
    kept = workspace.for_page(request, space)
    link = linked(workspace.read(request, kept, ""), slug)
    if isinstance(link, Why):
        return page(request, link, f"{board}/tasks/{slug}")
    return RedirectResponse(link, status_code=HTTPStatus.FOUND)


def page(
    request: Request, why: Why, task: str, status: int = HTTPStatus.OK
) -> Response:
    """The short page of `why`, with the thread's address when it has one and the way back
    to the task's address `task`."""
    title, said, thread = why
    shown = Thread(title=title, said=said, task=task, thread=thread)
    return HTMLResponse(
        render.section("thread.html", shown, request),
        status_code=status,
        headers=render.HEADERS,
    )
