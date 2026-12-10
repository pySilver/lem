"""Whether the owner is away from the Mac, which moves the questions of a talk to the Inbox
(criteria 1 and 2 of `docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`).

The facts are the Mac's, not agterm's: the time since the last key or mouse input of the whole
Mac, and the moment its screen locked, None while it is not locked. His words, in Part 6 of his
plan of 2026-12-07: "Being away from computer and away from agterm are two different things."
A read of the Mac that failed is no fact, and never an away Mac: the caller logs it and moves
nothing.
"""

from datetime import timedelta
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lem.records.base import Moment

# No input for this long is away: Slack's default, which the owner's plan of 2026-12-07 (Part 6)
# takes as a first try ("we can battle test it and adjust when needed"). The board server's log
# of each move gives the count that a later change reads.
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
