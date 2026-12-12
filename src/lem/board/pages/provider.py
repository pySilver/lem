"""The typed pages of the server, drawn from the board it keeps of each workspace.

A whole page draws its view, its panel and its switcher; a request of the task frame
(`Turbo-Frame: task`, a click on a card) draws the task frame alone (`TaskFrame`, what
`fragment.html` shows): no frame of the board, no view, no switcher, and a world that holds the
facts of the opened task alone (`gather.gather`, `alone`), so it asks no peer, counts no
workspace and reads no other task's acts.
"""

from typing import TYPE_CHECKING
from urllib.parse import parse_qs

from lem.board import prefs
from lem.board.pages import joined, live, spaces, workspace
from lem.board.views import pages
from lem.board.views.backlog.wanted import wanted
from lem.board.views.panel import opened
from lem.kernel import clock

if TYPE_CHECKING:
    from starlette.requests import Request

    from lem.board.inputs.page import Page, TaskFrame
    from lem.board.inputs.parts import Note
    from lem.board.inputs.switcher import Switcher, Workspaces
    from lem.board.views.world import World
    from lem.store.places import Workspace

FRAME = "task"


def inputs(
    request: Request, space: Workspace | None, version: str
) -> Page | TaskFrame | Workspaces:
    """Draw the route from the workspace's kept board, at the version its stamp read."""
    if space is None:
        return index(request)
    found = workspace.for_page(request, space)
    alone = framed(request)
    drawn = workspace.read(request, found, version, alone=alone)
    note = live.note_of(space.checkout, drawn.viewer.task)
    kept = retention(found.found.settings.state.keep_days)
    if alone:
        return pages.task_frame(drawn, note, kept)
    return whole(request, joined.with_addons(request, drawn), note, kept)


def index(request: Request) -> Workspaces:
    """The index of the workspaces, this computer's and the joined ones'."""
    state = request.app.state
    return spaces.index(
        joined.combined(request, joined.local_rows(request)),
        state.facts.host,
        now=clock.now(),
        problem=joined.peer_problem(request),
    )


def whole(
    request: Request, drawn: World, note: Note | None, kept: opened.Retention
) -> Page:
    """A whole page, its view, its panel and its switcher drawn from the one world `drawn`,
    so that what waits for the owner is read once for it (`World.waiting`)."""
    return pages.page(
        drawn,
        wanted(parse_qs(str(request.query_params))),
        note,
        kept,
        switcher=switcher_of(request, drawn),
    )


def framed(request: Request) -> bool:
    """Whether the request draws the task frame alone: a request of the frame, from a page
    that is not the native task page, which is the panel whole (`Page`)."""
    frame = request.headers.get("turbo-frame") == FRAME
    return frame and not prefs.asker_of(request).native


def switcher_of(request: Request, drawn: World) -> Switcher | None:
    """The switcher of a whole page: this workspace's own counts, the other workspaces' as
    the watch kept them, and the joined computers' rows."""
    rows = joined.combined(request, joined.local_rows(request, spaces.current(drawn)))
    return spaces.menu(
        rows,
        drawn.viewer.workspace,
        drawn.viewer.host,
        now=drawn.clock.now,
        joined=joined.has_peers(request),
    )


def retention(days: int) -> opened.Retention:
    """What the settings give a task's Overview."""
    return opened.Retention(keep_days=days)
