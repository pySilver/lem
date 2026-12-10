"""The Mac's read for one pass of the board server's Inbox turn, and the words the server's log
says of it (`docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`, task 3, criteria 1, 2
and 9).

The read is made at most once for the pass, and only when a workspace has a task whose talk could
move (`moves.py`), so a pass with no talk question runs no `ioreg`. A read that failed is no
fact (`ports/mac.py`, `Unread`): it moves nothing and withdraws nothing, and the log has its line
once for each change of its words (`move_step.py`, `Said`).
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.model.owner import away as rule
from lem.ports.mac import Presence

if TYPE_CHECKING:
    from lem.ports.mac import Mac, Unread
    from lem.records.base import Moment


@dataclass(slots=True, kw_only=True)
class Away:
    """This Mac, read once for the pass at its first need, and the pass's moment, which the
    look of each workspace has too: its read, None until then."""

    mac: Mac
    now: Moment
    read: Presence | Unread | None = None

    def presence(self) -> Presence | Unread:
        """What the Mac said at the pass's first need of it."""
        if self.read is None:
            self.read = self.mac.presence()
        return self.read

    def away(self) -> bool:
        """Whether the owner is away from the Mac: never after a read that failed."""
        found = self.presence()
        if not isinstance(found, Presence):
            return False
        return rule.away(found.idle, found.locked_since, self.now)

    def back(self) -> bool:
        """Whether the owner is at the Mac: never after a read that failed."""
        found = self.presence()
        if not isinstance(found, Presence):
            return False
        return not rule.away(found.idle, found.locked_since, self.now)


def said_of(found: Presence, now: Moment) -> str:
    """The idle time and the lock the read gave, as the log line of a move says them."""
    idle = f"no input for {int(found.idle.total_seconds())} s"
    if found.locked_since is None:
        return f"{idle}, screen not locked"
    locked = int((now - found.locked_since).total_seconds())
    return f"{idle}, screen locked for {locked} s"


def moved_line(slug: str, count: int, said: str) -> str:
    """The log's line of one move: the task, its number of questions, and the read's words."""
    noun = "question" if count == 1 else "questions"
    return f"moved {slug} ({count} {noun}) to the Inbox: {said}"
