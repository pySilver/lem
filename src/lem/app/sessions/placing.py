"""Where a task's new session goes: the workspace of agterm it opens in, and the opening the
terminal makes.

A new session opens in the workspace of the task's newest session, else the caller's, else that
of a task it is queued after, else that of the repository's newest session, while agterm still
has that workspace; with none of them it is refused (`session.workspace_for` on `main`). The
refusal says what Lem saw: no session of the task or of the repository is on record, or no
session is open in the workspace where they ran, or that workspace is closed, since agterm's list
of sessions does not tell the two apart. Its fix is the one step that works with no caller: the
owner runs `lem session open SLUG` in a session of agterm whose folder is in the repository,
whose workspace is then the caller's (`cli/place.py`, `folder`); a workspace he opens afresh is
named by no session on record (`docs/plans/2026-12-07-no-workspace-refusal-says-the-truth.md`,
decision 3).
"""

from typing import TYPE_CHECKING

from lem.app.sessions import log, seen
from lem.kernel.errors import Refusal
from lem.ports.terminal import Opening
from lem.store import task_file

if TYPE_CHECKING:
    from lem.app.sessions.here import Here
    from lem.records.task import Task


def workspace_for(here: Here, task: Task) -> str:
    """The workspace a new session of the task opens in; refused when nothing names one."""
    return workspace_named(here, task.slug, task.after)


def workspace_named(here: Here, slug: str, after: tuple[str, ...]) -> str:
    """The workspace a new session of the task `slug`, queued after `after`, opens in, with no
    read of its record; refused when nothing names one."""
    panes = seen.listed(here)
    known = {pane.workspace for pane in panes.values()}
    caller = panes.get((here.caller or "").upper())
    found = (
        workspace_of(here, slug),
        caller.workspace if caller else None,
        *(workspace_of(here, one) for one in after),
    )
    chosen = next((space for space in found if space and space in known), None)
    if chosen is not None:
        return chosen
    chosen = repository_newest(here)
    if chosen is None or chosen not in known:
        raise refused(slug, ran=found[0], newest=chosen)
    return chosen


def refused(slug: str, *, ran: str | None, newest: str | None) -> Refusal:
    """The refusal when no workspace of agterm is known for the task: no session of it or of
    the repository is on record (`newest` is none), or no session is open in the workspace where
    its sessions ran (`ran`), else the repository's newest session, or that workspace is closed:
    the workspaces Lem knows are those of the sessions agterm lists, so an open workspace with no
    session looks the same as a closed one. Never that the owner asked, as the board server's
    wakes reach it too (`board/duties/wakes.py`)."""
    if newest is None:
        gone = (
            "no session of it or of this repository is on record, and this runs in no "
            "session of agterm"
        )
    else:
        where = (
            f"the sessions of {slug}"
            if ran
            else "the newest session of this repository"
        )
        gone = (
            f"no session is open in the agterm workspace where {where} ran, or that workspace "
            "is closed, and this did not run in a session of agterm"
        )
    return Refusal(
        "no-workspace",
        f"no workspace of agterm is known for {slug}: {gone}",
        f"the owner runs lem session open {slug} in a session of agterm whose folder is in "
        "this repository, and the task's session then opens in the workspace of that session",
    )


def workspace_of(here: Here, slug: str | None) -> str | None:
    """The workspace of the task's newest session, when Lem opened one and named it."""
    if slug is None:
        return None
    newest = log.newest_open(log.read(here.folder(slug)))
    return newest.workspace if newest else None


def repository_newest(here: Here) -> str | None:
    """The workspace of the newest session Lem opened for any task of the repository, read
    from each task's folder, so that a record that does not read takes no part."""
    folders = (path.parent for path in task_file.paths(here.where.state))
    newest = log.newest_in(folders)
    return newest.workspace if newest else None


def opening(here: Here, task: Task, line: str) -> Opening:
    """The task's session to open in the main checkout on the launch line `line`."""
    return opening_named(here, task.slug, task.after, line)


def opening_named(here: Here, slug: str, after: tuple[str, ...], line: str) -> Opening:
    """The session of the task `slug` to open in the main checkout on the launch line `line`,
    with no read of its record."""
    workspace = workspace_named(here, slug, after)
    cwd = str(here.where.checkout)
    return Opening(name=slug, cwd=cwd, command=(line,), workspace=workspace)
