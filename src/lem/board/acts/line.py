"""`POST /HOST/WORKSPACE/lines/SESSION/session`: the owner's click on the row of a line of an open
that waits for him, which brings up the session that asks it
(`docs/plans/2026-12-13-shape-question-waits-on-the-board.md`, task 3; the line's record is
`store/open_lines.py`).

The session carries no task, so the act is not the task's (`session.py`): it finds the session
among the lines of the workspace (`jump.lined`), not in the task records, selects it in agterm in
whichever window of this Mac holds it (`Terminal.select`), opens nothing and writes no journal.
Through the tailnet door there is no jump, as the phone is not this Mac (`jump.DOOR`).

The answer is the board's jump answer, `{"done": true, "said": ...}` or `{"done": false, "said":
...}`, which the page shows beside what was clicked.
"""

from http import HTTPStatus
from typing import TYPE_CHECKING

from starlette.concurrency import run_in_threadpool

from lem.app.sessions import here
from lem.board import listener
from lem.board.acts import jump, session
from lem.board.pages import place
from lem.kernel.errors import Fault, Refusal

if TYPE_CHECKING:
    from starlette.requests import Request
    from starlette.responses import Response

    from lem.store.places import Workspace

SWITCHED = "Switched to the session that asks."


def selected(space: Workspace, named: str) -> str | None:
    """Select the session that asks a line of an open of the workspace and that `named`
    names; None when no line of the workspace is asked in it. A select that agterm refused is
    a refusal with its repair."""
    kept = jump.lined(space, named)
    if kept is None:
        return None
    try:
        here.bound(space.checkout).ports.terminal.select(kept)
    except Fault as fault:
        raise Refusal(
            "not-switched",
            f"agterm did not switch to the session that asks: {fault}.",
            "select the session in agterm",
        ) from fault
    return SWITCHED


async def endpoint(request: Request) -> Response:
    """Bring up the session that asks the line of the address, and say what came of it."""
    if listener.at_door(request):
        return jump.answered(jump.DOOR, HTTPStatus.FORBIDDEN, done=False)
    refused = listener.act_refusal(request)
    if refused is not None:
        return jump.answered(refused, HTTPStatus.FORBIDDEN, done=False)
    space = place.workspace(request)
    named = request.path_params["session"]
    try:
        said = await run_in_threadpool(selected, space, named)
    except Refusal as refusal:
        return jump.answered(
            session.line_of(refusal), HTTPStatus.UNPROCESSABLE_ENTITY, done=False
        )
    if said is None:
        return jump.answered(jump.NONE, HTTPStatus.NOT_FOUND, done=False)
    return jump.answered(said, HTTPStatus.OK, done=True)
