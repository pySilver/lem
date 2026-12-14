"""The workspace a page draws, from the board the server keeps of it (`observations.py`): its
records, settings, sessions, merge bases and lines of an open as kept, every other task's branch
as kept, and the branch of the task the page opens at one read of its tip: the one its stamp
read (`stamps.py`), so that the page's token names the commit it shows. Its facts are the
board's when the board read them at that commit, else read at the request. The newer release of
Lem is the one the server's look holds (`release_look.HELD`), on a page of this board alone: a
page it renders for a joined board shows none (`Viewer.relayed`)."""

from dataclasses import replace
from typing import TYPE_CHECKING

from lem.board import release_look
from lem.board.duties import queue
from lem.board.duties.memory import MEMORY
from lem.board.pages import stamps, viewer
from lem.board.views import branch, gather

if TYPE_CHECKING:
    from starlette.requests import Request

    from lem.board.pages.kept import Kept
    from lem.board.views import world
    from lem.board.views.ask import Ask
    from lem.store.places import Workspace


def for_page(request: Request, space: Workspace) -> Kept:
    """The board whose version this request's stamp read, else the one kept now, which holds
    the task the request shows when its record is on disk."""
    found: Kept | None = getattr(request.state, "kept", None)
    if found is None:
        return request.app.state.boards.of(space, stamps.slug_of(request))
    return found


def read(
    request: Request, board: Kept, version: str, *, alone: bool = False
) -> world.World:
    """Draw the workspace from the kept board; only the opened task's branch is read now.
    `alone` reads the facts beside the records of the opened task alone, for its task frame
    (`gather.gather`)."""
    found = board.found
    space = found.here.where
    wanted = asking(request, board, version)
    drawn = gather.gather(space.checkout, wanted, found.read, alone=alone)
    problems = (board.problem,) if board.problem else ()
    return replace(
        drawn,
        unknown=None if drawn.demo else found.unknown,
        problems=(
            *drawn.problems,
            *found.lines.unread,
            *problems,
            *MEMORY.problems_of(space.checkout),
        ),
        queue_failures=queue.failures(MEMORY.of(space.checkout).problems.copy()),
        running=MEMORY.of(space.checkout).running(),
        release=None if drawn.viewer.relayed else release_look.HELD.shown,
    )


def asking(request: Request, board: Kept, version: str) -> Ask:
    """What the page asks of the kept board: its records, settings, sessions and merge bases,
    the tasks' branches as `branches` gives them, and the backlog its workspace's keeper
    keeps between pages."""
    found = board.found
    space = found.here.where
    wanted = viewer.asking(request, space, found.settings.branch.base, version)
    wanted = replace(
        wanted,
        git=found.here.ports.git,
        listed=found.listed,
        bases=found.bases,
        shelf=request.app.state.boards.keeper(space).shelf,
        lines=found.lines.waiting,
    )
    return replace(wanted, kept=branches(request, board, wanted))


def branches(request: Request, board: Kept, wanted: Ask) -> dict[str, branch.Branched]:
    """Every other task's branch as kept, and the opened task's at the tip its stamp read: as
    kept when the board read it at that commit, else read now; without that read, the draw
    reads the tip itself (`gather.branch_of`)."""
    others = board.others(wanted.viewer.task)
    read: stamps.Tip | None = getattr(request.state, "tip", None)
    if read is None or read.slug != wanted.viewer.task:
        return others
    facts = board.at_tip(read.slug, read.sha) if read.sha else None
    if facts is None:
        here = board.found.here
        checkout = here.where.checkout
        facts = branch.at_tip(here.ports.git, checkout, read.sha, wanted.place)
    return {**others, read.slug: facts}
