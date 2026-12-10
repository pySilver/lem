"""The Mac's facts that tell whether the owner is at it: the time since its last key or mouse
input, and the moment its screen locked. `model/owner/away.py` decides from them; the board
server's Inbox pass reads them once for each pass.

A read that failed is a value of its own, `Unread`, with the reason the caller logs: never an
idle Mac and never a Mac in use, so that a broken read moves no question.
"""

from datetime import timedelta
from typing import Protocol

from lem.records.base import Frozen, Moment


class Presence(Frozen, frozen=True, kw_only=True):
    """What the Mac said: the time since its last key or mouse input (`idle`), and the moment
    the screen of the session on its console locked (`locked_since`), None while it is not
    locked."""

    idle: timedelta
    locked_since: Moment | None = None


class Unread(Frozen, frozen=True, kw_only=True):
    """A read of the Mac that failed or gave no value, and why, in words the log shows."""

    why: str


class Mac(Protocol):
    """This Mac's input and its lock, read at the moment of the call."""

    def presence(self) -> Presence | Unread: ...
