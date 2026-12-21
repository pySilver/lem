"""The line of a task's `sessions.jsonl` that the owner's Inbox reply reaches: the task's own
session. Its first line is the first line of the task at or after the open that carries the task,
in that open's agterm session, that names an agent's session and is no `fork`. A later line is
its own when it carries the same agent session id (a compaction), or when it is a `clear`, a
`resume` or a `startup` of no child in that agterm session (a restart of the agent in its pane,
as agterm's re-run of the launch line); the newest of them is the line. A reviewer or a seat's
worker that starts under the task in its pane is a child (`SessionLine.child`), and a `startup`
with no mark, of the release before, counts only by its id, so neither is the line when newer.
A fork starts a thread that the reply does not wake, and a line before the open is a session
that the open did not take. The hook writes a line's moment in whole seconds, so the open's
moment is cut to them.

The Inbox (`addons/inbox/live.py:session_of`) sends a reply to this line's session, and `lem
session list` names its agent and its id (`listing.entry`), so that the two name one session.
"""

from typing import TYPE_CHECKING

from lem.app.sessions import log
from lem.store import sessions

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from lem.records.sessions import SessionLine

# The sources of a line that restart the agent in its own pane with a session of another id.
RESTARTS = ("clear", "resume")


def reached(
    folder: Path, slug: str, since: datetime, pane: str | None
) -> SessionLine | None:
    """The line of the task `slug` in the task folder `folder` that a reply reaches, by the open
    of the moment `since` in the agterm session `pane` (any pane when None); None when no line of
    the task is that one."""
    lines = since_open(folder, slug, since)
    for at, line in enumerate(lines):
        if opens(line, pane):
            return own_of(line, lines[at + 1 :])
    return None


def own_of(first: SessionLine, later: list[SessionLine]) -> SessionLine:
    """The newest line of the task's session whose first line is `first`, among the lines
    `later` written after it."""
    own = first
    for line in later:
        if followed(own, line, first.pane):
            own = line
    return own


def since_open(folder: Path, slug: str, since: datetime) -> list[SessionLine]:
    """The lines of the task `slug` that name an agent's session, from the second of `since` on,
    in the order they were written."""
    start = since.replace(microsecond=0)
    return [
        line
        for line in sessions.read(folder)
        if line.task == slug and line.session_id and line.at >= start
    ]


def opens(line: SessionLine, pane: str | None) -> bool:
    """Whether `line` can be the first line of the open in the agterm session `pane`."""
    if line.source == "fork":
        return False
    return pane is None or log.same(line.pane, pane)


def followed(own: SessionLine, line: SessionLine, pane: str | None) -> bool:
    """Whether `line` is the task's session after its line `own`: the same agent session, or a
    `clear`, a `resume` or a `startup` of no child (`SessionLine.child`) in its agterm session
    `pane`; never a line of a child or a fork."""
    if line.source == "fork" or line.child:
        return False
    if line.session_id == own.session_id:
        return True
    if not log.same(line.pane, pane):
        return False
    if line.source in RESTARTS:
        return True
    return line.source == "startup" and line.child is False
