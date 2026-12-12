"""The stamps of the workspace and task shown by a request: the version of the board the server
keeps (`observations.py`), and the stamp of the open task, read at the request: what its panel
reads of its folder and its worktree, and the tip of its branch, which the page then draws that
task's branch at (`workspace.py`).

What the panel reads is `views/previews.py`'s to say, for the draw and for this stamp alike
(`previews.watched`): the stamp of each folder whose files' names the panel lists, and of each
file whose body, title or facts the tab of the request reads, so that a file the panel shows
moves the stamp, and a file it does not show moves nothing. A stream polls it every 0.5 s while
its panel is open (`stream.py`). A request that names no panel of a task on the board (a
stream with no address of a page) takes the stamp of every file of the task's folder.

The tip is in the stamp because a page reads it live, never from the kept board: a commit that
comes between a panel's draw and its stream's open moves no version, and only the tip in the
panel's token tells the stream at its open that the tab shows an older commit (`stream.py`,
`behind`). It is the tip the watch reads (`ref_files.py`), kept while the ref files stay, so a
poll starts no git while no ref moved."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.board import watched
from lem.board.pages import ref_files, viewer
from lem.board.views import gather, previews
from lem.kernel.stamps import sealed
from lem.ports.faults import Unanswered
from lem.store import places

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from starlette.requests import Request

    from lem.app.sessions.here import Here
    from lem.board.inputs.layout import Viewer
    from lem.board.pages.kept import Kept
    from lem.board.pages.observations import Observations
    from lem.kernel.stamps import Stamp
    from lem.records.record import Record


type Stamps = tuple[Stamp | None, ...]


@dataclass(frozen=True, slots=True)
class Tip:
    """The tip of the open task's branch, as the request's stamp read it: None when git found
    none."""

    slug: str
    sha: str | None


def shown(
    request: Request, state: Path, space: places.Workspace | None = None
) -> watched.ViewStamp:
    """The kept board's version, which the page then draws from, and the open task's stamp;
    the files' stamps alone in an app with no kept boards."""
    slug = slug_of(request)
    server = request.app.state
    boards: Observations | None = getattr(server, "boards", None)
    paged = getattr(server, "page_inputs", None) is not None
    if space is None or boards is None or not paged:
        return watched.look(state, server.home, slug, memory_of(request, state))
    kept = boards.of(space, slug)
    request.state.kept = kept
    request.state.tip = tip_of(kept, slug) if slug else None
    return watched.ViewStamp(
        version=kept.version,
        watched=opened(request, kept, slug, request.state.tip) if slug else "",
    )


def moved(request: Request, state: Path, stamp: watched.ViewStamp) -> bool:
    """Whether a watched file, or the server's memory that a page shows (`memory_of`), moved
    after the request read `stamp`: the kept board's version is of them as the watch's last
    tick read them, and the open task's stamp of its files at the request, while a draw reads
    them itself, later. A stream's open takes its own draw for the tab's page when the tab's
    token is that version, so a file written between the tab's draw and the watch's next tick
    reaches the open's draw alone, and no push ever sends it (the live sign stayed amber after
    a fresh look at GitHub, 2026-12-01). A line of the memory set and taken away between two
    ticks moves no version at all (the sign stayed red, the same day)."""
    home = request.app.state.home
    memory = memory_of(request, state)
    slug = slug_of(request)
    kept: Kept | None = getattr(request.state, "kept", None)
    if kept is None:
        return watched.look(state, home, slug, memory) != stamp
    if watched.look(state, home, revision=memory).version != kept.files:
        return True
    if not slug:
        return False
    return opened(request, kept, slug, request.state.tip) != stamp.watched


def opened(request: Request, kept: Kept, slug: str, tip: Tip | None) -> str:
    """The stamp of the open task `slug`: of what the panel of the request reads of its
    folder and its worktree (`previews.watched`), else of every file of its folder; with the
    tip of its branch when it was read."""
    revision = "" if tip is None else f"tip {tip.sha}"
    space = kept.found.here.where
    record = record_of(kept, slug)
    looked = panel_of(request)
    if record is None or looked is None or looked.task != slug:
        return watched.digest(watched.task_files(space.state, slug), revision)
    return sealed(read_by(space, record, looked), revision)


def read_by(space: places.Workspace, record: Record, looked: Viewer) -> Stamps:
    """The stamps of what the panel of `looked` reads of the folder and the worktree of the
    task of `record`, where the board's draw finds them (`gather.py`)."""
    slug = record.task.slug
    where = places.task_folder(space.state, slug)
    worktree = space.checkout / gather.WORKTREES / slug
    return previews.watched(record, looked, where, worktree)


def panel_of(request: Request) -> Viewer | None:
    """Who asks for the page of `request`, and its task, tab and file; None for a request of
    no page, such as a stream whose open names no address of one."""
    if getattr(request.state, "page_route", None) is None:
        return None
    return viewer.viewer_of(request)


def record_of(kept: Kept, slug: str) -> Record | None:
    """The readable record of the task `slug` on the board, or None."""
    named = (one for one in kept.found.read.readable if one.task.slug == slug)
    return next(named, None)


def tip_of(kept: Kept, slug: str) -> Tip | None:
    """The tip of the branch of the task `slug`, read now; None when the board holds no
    readable record of it, or its record names no branch."""
    record = record_of(kept, slug)
    if record is None or not record.task.branch:
        return None
    return Tip(slug=slug, sha=branch_tip(kept.found.here, record.task.branch))


def branch_tip(here: Here, branch: str) -> str | None:
    """The tip of the local branch `branch`, as the watch reads every branch's tip: kept while
    the ref files stay (`ref_files.py`), so that a poll of an open panel starts no git; one
    read of git's when those do not read."""
    checkout = here.where.checkout
    try:
        tips = ref_files.REFS.tips(here.ports.git, checkout)
    except Unanswered:
        return here.ports.git.tip(checkout, branch)
    return tips.local.get(branch)


def slug_of(request: Request) -> str | None:
    """The task a request shows: its address's, or its query's `task`."""
    return request.path_params.get("slug") or request.query_params.get("task")


def memory_of(request: Request, state: Path) -> str:
    """The revision of the server's memory that a page shows (`live.revision`); pages with a
    provider require it."""
    server = request.app.state
    if getattr(server, "page_inputs", None) is not None:
        return server.memory_revision(state)
    revision: Callable[[Path], str] | None = getattr(server, "memory_revision", None)
    return revision(state) if revision else ""
