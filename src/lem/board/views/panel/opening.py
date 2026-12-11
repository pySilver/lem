"""Whether a click on a task opens a session of it first (`board_model.opens_session` on
`main`): nothing says its session lives, or it lives and the guard logged its stop; and `lem
session open` would take it (`phase_or_none`: not parked, not two releases back, not ended
unless its worktree stays for the cleanup), and its dependencies allow the session to open."""

from typing import TYPE_CHECKING

from lem.app.sessions.phase import phase_or_none
from lem.model.task import behind

if TYPE_CHECKING:
    from lem.board.views.world import Seen, World


def opens(world: World, seen: Seen) -> bool:
    """Whether a click on the task of `seen` opens a fresh session of it first."""
    task, session = seen.record.task, seen.session
    held_back = task.status == "queued" and not after_ready(world, seen)
    if session is None or held_back:
        return False
    if session.live:
        return seen.stop is not None
    return phase_or_none(task, worktree=seen.worktree) is not None


def after_ready(world: World, seen: Seen) -> bool:
    """Whether the queued task's dependencies allow a session turn."""
    records = tuple(each.record for each in world.tasks)
    return behind.session_refusal(seen.record.task, records) is None
