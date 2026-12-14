"""`POST /HOST/WORKSPACE/tasks/SLUG/session`: "Open the session", the board's first act, on the
owner's click on a row, a card or a task's header (`serve.act_session` and `serve.agterm_act` on
`main`). agterm gives a page served over http no bridge, so the page asks the server, which goes to
the task's session (`going.py`).

The answer is JSON, `{"done": true, "said": ...}` or `{"done": false, "said": ...}`, which the
page shows beside what was clicked.
"""

from http import HTTPStatus
from typing import TYPE_CHECKING

from starlette.concurrency import run_in_threadpool

from lem.app.sessions import here
from lem.board import listener
from lem.board.acts import going, jump
from lem.board.pages import place
from lem.kernel import clock
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from pathlib import Path

    from starlette.requests import Request
    from starlette.responses import Response

ENDS = (".", "?", "!")


def gone_to(checkout: Path, slug: str, via: going.Via) -> str:
    """Go to the session of the task `slug` of the workspace of `checkout`."""
    return going.gone_to(here.bound(checkout), slug, via, clock.now())


async def endpoint(request: Request) -> Response:
    """Go to the session of the task of the address, and say what came of it."""
    refused = listener.act_refusal(request)
    if refused is not None:
        return jump.answered(refused, HTTPStatus.FORBIDDEN, done=False)
    space = place.workspace(request)
    slug = request.path_params["slug"]
    via: going.Via = "door" if listener.at_door(request) else "local"
    try:
        said = await run_in_threadpool(gone_to, space.checkout, slug, via)
    except Refusal as refusal:
        return jump.answered(
            line_of(refusal), HTTPStatus.UNPROCESSABLE_ENTITY, done=False
        )
    return jump.answered(said, HTTPStatus.OK, done=True)


def line_of(refusal: Refusal) -> str:
    """A refusal's reason and its repair, as one line."""
    why = refusal.why
    fix = refusal.fix.rstrip(".")
    if why.endswith(ENDS):
        return f"{why} {capital(fix)}."
    return f"{capital(why)}: {fix}."


def capital(words: str) -> str:
    """The words with their first letter in capitals."""
    return words[:1].upper() + words[1:]
