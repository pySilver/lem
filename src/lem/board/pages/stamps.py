"""The stamps of the workspace and task shown by a request: the version of the board the server
keeps (`observations.py`), and the stamp of the open task's own files, read at the request."""

from typing import TYPE_CHECKING

from lem.board import watched

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from starlette.requests import Request

    from lem.board.pages.observations import Observations
    from lem.store.places import Workspace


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
        return watched.look(state, server.home, slug, acts_of(request, state))
    request.state.kept = boards.of(space, slug)
    task = watched.digest(watched.task_files(state, slug)) if slug else ""
    return watched.ViewStamp(version=request.state.kept.version, watched=task)


def slug_of(request: Request) -> str | None:
    """The task a request shows: its address's, or its query's `task`."""
    return request.path_params.get("slug") or request.query_params.get("task")


def acts_of(request: Request, state: Path) -> str:
    """Pages with a provider require the owner's act revision."""
    server = request.app.state
    if getattr(server, "page_inputs", None) is not None:
        return server.act_revision(state)
    revision: Callable[[Path], str] | None = getattr(server, "act_revision", None)
    return revision(state) if revision else ""
