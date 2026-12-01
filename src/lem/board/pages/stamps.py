"""The stamps of the workspace and task shown by a request: the version of the board the server
keeps (`observations.py`), and the stamp of the open task, read at the request: its own files, and
the tip of its branch, which the page then draws that task's branch at (`workspace.py`).

The tip is in the stamp because a page reads it live, never from the kept board: a commit that
comes between a panel's draw and its stream's open moves no version, and only the tip in the
panel's token tells the stream at its open that the tab shows an older commit (`stream.py`,
`behind`)."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.board import watched

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from starlette.requests import Request

    from lem.board.pages.kept import Kept
    from lem.board.pages.observations import Observations
    from lem.store.places import Workspace


@dataclass(frozen=True, slots=True)
class Tip:
    """The tip of the open task's branch, as the request's stamp read it: None when git found
    none."""

    slug: str
    sha: str | None


def shown(
    request: Request, state: Path, space: Workspace | None = None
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
        watched=opened(state, slug, request.state.tip) if slug else "",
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
    return opened(state, slug, request.state.tip) != stamp.watched


def opened(state: Path, slug: str, tip: Tip | None) -> str:
    """The stamp of the open task: its files', with the tip of its branch when it was read."""
    files = watched.task_files(state, slug)
    if tip is None:
        return watched.digest(files)
    return watched.digest(files, f"tip {tip.sha}")


def tip_of(kept: Kept, slug: str) -> Tip | None:
    """The tip of the branch of the task `slug`, read now; None when the board holds no
    readable record of it, or its record names no branch."""
    found = kept.found
    named = (one for one in found.read.readable if one.task.slug == slug)
    record = next(named, None)
    if record is None or not record.task.branch:
        return None
    here = found.here
    sha = here.ports.git.tip(here.where.checkout, record.task.branch)
    return Tip(slug=slug, sha=sha)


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
