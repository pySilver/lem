"""The line of a task's `sessions.jsonl` that the owner's Inbox reply reaches: the newest line of
the task that names an agent's session, is no `fork`, and is not older than the open that carries
the task. A fork of the same pane starts a thread that the reply does not wake, and a line before
the open is a session of the pane that the open did not take.

The Inbox (`addons/inbox/live.py:session_of`) sends a reply to this line's session, and `lem
session list` names its agent and its id (`listing.entry`), so that the two name one session.
"""

from typing import TYPE_CHECKING

from lem.store import sessions

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from lem.records.sessions import SessionLine


def reached(folder: Path, slug: str, since: datetime) -> SessionLine | None:
    """The line of the task `slug` in the task folder `folder` that a reply reaches, by the open
    of the moment `since`; None when no line of the task is that one."""
    newest = reversed(sessions.read(folder))
    return next(
        (
            line
            for line in newest
            if line.session_id
            and line.source != "fork"
            and line.at >= since
            and line.task == slug
        ),
        None,
    )
