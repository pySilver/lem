"""The update of Lem from the board, the board's second act, on the owner's confirm
(`docs/plans/2026-12-13-board-offers-the-new-release-with-its-changelog.md`, task 3; criteria 2,
3, 5, 7, 8 and 11). Its addresses are this board's own: no route of a joined board's name passes
them on (`addons/peers/routes.py` relays only a read, and only under a joined board's name), so a
page updates the Mac whose board serves it.

- `GET /api/update`: the body of the update's overlay (`templates/update_body.html`), from what the
  update offers this Mac now (`app/update/offer.py`). It asks GitHub nothing; it reads the
  installs, which runs Codex's lists, so only a click on Update asks for it. It installs nothing.
- `POST /api/update`, with `{"to": NUMBER, "plan": DIGEST}`: the confirm. It is refused, as the
  session act is, unless it comes from the board's own page on this Mac or through the door
  (`listener.act_refusal`); else it starts `lem update --to NUMBER --plan DIGEST --yes`
  (`update_start.py`) and answers `{"attempt": ID}`, the run it started or the one that holds
  the lock. A start that failed, or said no first line in time, answers `{"said": WHY}`.
- `GET /api/update/state`: the record of the last update (`update.json`, null with none), the
  release of the Lem that serves this board, the merges it runs in every workspace (the set its
  hand-over waits for, `handover.py`), whether the update's step of Lem's app ended done, after
  which the board restarts on the new release, and, once the update ended, whether the sidebar's
  notice rests on the installs after it (`release_look.Looker.caught_up`, which reads them again
  when it does not), so that the page the overlay reloads shows the notice of those installs.
"""

from http import HTTPStatus
from typing import TYPE_CHECKING, Annotated

import msgspec
from starlette.concurrency import run_in_threadpool
from starlette.responses import HTMLResponse, JSONResponse, Response

from lem.app.update import offer, record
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
    of Lem's app ended done, and whether the notice rests on the installs after its end."""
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
