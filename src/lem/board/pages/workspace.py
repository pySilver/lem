"""The workspace a page draws, from the board the server keeps of it (`observations.py`): its
records, settings, sessions and merge bases as kept, every other task's branch as kept, and the
branch of the task the page opens read at the request, from one read of its tip."""

from dataclasses import replace
from typing import TYPE_CHECKING

from lem.board.duties.memory import MEMORY
from lem.board.pages import stamps, viewer
from lem.board.views import gather

if TYPE_CHECKING:
    from starlette.requests import Request

    from lem.board.pages.kept import Kept
    from lem.board.views import world
    from lem.store.places import Workspace


def for_page(request: Request, space: Workspace) -> Kept:
    """The board whose version this request's stamp read, else the one kept now, which holds
    the task the request shows when its record is on disk."""
    found: Kept | None = getattr(request.state, "kept", None)
    if found is None:
        return request.app.state.boards.of(space, stamps.slug_of(request))
    return found


def read(request: Request, board: Kept, version: str) -> world.World:
    """Draw the workspace from the kept board; only the opened task's branch is read now."""
    found = board.found
    space = found.here.where
    wanted = viewer.asking(request, space, found.settings.branch.base, version)
    wanted = replace(
        wanted,
        place=replace(wanted.place, history=found.settings.branch.history),
        git=found.here.ports.git,
        listed=found.listed,
        bases=found.bases,
        kept=board.others(wanted.viewer.task),
    )
    drawn = gather.gather(space.checkout, wanted, found.read)
    problems = (board.problem,) if board.problem else ()
    return replace(
        drawn,
        unknown=None if drawn.demo else found.unknown,
        problems=(*drawn.problems, *problems, *MEMORY.problems_of(space.checkout)),
        running=MEMORY.of(space.checkout).running(),
    )
