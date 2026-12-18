"""Whether the owner is away from the Mac, which moves the questions of a talk to the Inbox.

The facts are the Mac's, not agterm's: the time since the last key or mouse input of the whole
Mac, and the moment its screen locked, None while it is not locked. A read of the Mac that
failed is no fact, and never an away Mac: the caller logs it and moves nothing.
"""

from datetime import timedelta
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lem.records.base import Moment

# No input for this long is away. Slack's default is a first try. The board server logs each move
# for a later count.
IDLE = timedelta(minutes=10)
# A screen locked for this long is away, whatever the last input: the same plan, Slack's default
# and a first try too.
LOCKED = timedelta(minutes=1)


def away(idle: timedelta, locked_since: Moment | None, now: Moment) -> bool:
    """Whether the Mac had no input for `IDLE`, or its screen has been locked since
    `locked_since` for `LOCKED` at `now`."""
    if idle >= IDLE:
        return True
    return locked_since is not None and now - locked_since >= LOCKED
