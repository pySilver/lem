"""The rename of a task's old session, which the hand-over (`SLUG · handed off`) and the guard's
restart (`SLUG · replaced`) give it: never one of the owner's own sessions, which a here open
(`acts.HERE`) took for the task's shape and which keeps the name he gave it."""

from typing import TYPE_CHECKING

from lem.app.sessions import log

if TYPE_CHECKING:
    from lem.app.sessions.here import Here


def renamed(here: Here, slug: str, session: str, name: str) -> bool:
    """Name the task's old session `name`, unless it is the owner's own; whether it was."""
    if log.opened_here(log.read(here.folder(slug)), session):
        return False
    here.ports.terminal.rename(session, name)
    return True
