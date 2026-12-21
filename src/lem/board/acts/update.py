"""Update the Mac that serves this board on the owner's confirm. Joined routes relay reads only
(`addons/peers/routes.py`).

Read the local offer only on a click: listing installs runs Codex. Accept a confirm only from
the board's own page or through its door (`listener.act_refusal`). Give `update_start.py` the
release and digest shown, and return the attempt that started or holds the lock, or why the
start failed.

The state read gives the last attempt, this server's release and the merges its hand-over waits
for. Tell the overlay when the app step ended, what `lem update` says of an open Codex
conversation (`codex_resume.advice`), and when the sidebar knows the installs after the update
(`release_look.Looker.caught_up`), so a reload shows the right notice.
"""

from http import HTTPStatus
from typing import TYPE_CHECKING, Annotated

import msgspec
from starlette.concurrency import run_in_threadpool
from starlette.responses import HTMLResponse, JSONResponse, Response

from lem.app.update import codex_resume, offer, record
from lem.board import listener, release_look
from lem.board.acts import update_start
from lem.board.duties.memory import MEMORY
from lem.board.pages import render
from lem.board.views.frame import update as body_view
from lem.kernel import release
from lem.model.update.plan import THE_APP

if TYPE_CHECKING:
    from starlette.requests import Request

JSON = "application/json"
NUMBER = r"^[0-9]+(\.[0-9]+)*$"
DIGEST = r"^[0-9a-f]{16}$"
BODY = "update_body.html"
UNREAD = "The confirm names no release and no plan of the update."


class Confirm(msgspec.Struct, frozen=True, forbid_unknown_fields=True):
    """What the confirm names: the release and the digest of the plan the overlay showed."""

    to: Annotated[str, msgspec.Meta(pattern=NUMBER)]
    plan: Annotated[str, msgspec.Meta(pattern=DIGEST)]


class State(msgspec.Struct, frozen=True, kw_only=True):
    """The update's state as the overlay reads it."""

    run: record.Run | None
    release: str
    merges: tuple[str, ...]
    brewed: bool
    advice: tuple[str, ...]
    noticed: bool


async def offered(request: Request) -> Response:
    """The body of the update's overlay."""
    state = request.app.state
    found = await run_in_threadpool(offer.offered, state.home, state.environ)
    html = render.ENV.get_template(BODY).render(body=body_view.offered(found))
    return HTMLResponse(html, headers=render.HEADERS)


async def confirmed(request: Request) -> Response:
    """Start the update the owner confirmed, and answer with its attempt."""
    refused = listener.act_refusal(request)
    if refused is not None:
        return said(refused, HTTPStatus.FORBIDDEN)
    try:
        asked = msgspec.json.decode(await request.body(), type=Confirm)
    except msgspec.DecodeError:
        return said(UNREAD, HTTPStatus.BAD_REQUEST)
    state = request.app.state
    try:
        attempt = await run_in_threadpool(
            update_start.started, asked.to, asked.plan, state.home, state.environ
        )
    except update_start.NotStarted as error:
        return said(str(error), HTTPStatus.INTERNAL_SERVER_ERROR)
    return JSONResponse({"attempt": attempt}, headers=render.HEADERS)


async def state_of(request: Request) -> Response:
    """The update's state: its record, this server's release, its merges, whether the step
    of Lem's app ended done, the advice on Codex of its end, and whether the notice rests on
    the installs after its end."""
    state = request.app.state
    run = await run_in_threadpool(record.read, state.home)
    noticed = False
    if run is not None and run.ended is not None:
        looker = release_look.Looker(home=state.home, environ=state.environ)
        noticed = await run_in_threadpool(looker.caught_up)
    found = State(
        run=run,
        release=release.running(),
        merges=tuple(sorted(MEMORY.merges())),
        brewed=brewed(run),
        advice=() if run is None else codex_resume.advice(run),
        noticed=noticed,
    )
    return Response(msgspec.json.encode(found), media_type=JSON, headers=render.HEADERS)


def brewed(run: record.Run | None) -> bool:
    """Whether the step of Lem's app of `run` ended done."""
    return run is not None and any(map(app_done, run.steps))


def app_done(step: record.Ran) -> bool:
    """Whether `step` is the step of Lem's app, and it ended done."""
    return step.name == THE_APP and step.state == "done"


def said(words: str, status: HTTPStatus) -> Response:
    """An answer that says why, with its status."""
    return JSONResponse({"said": words}, status_code=status, headers=render.HEADERS)
