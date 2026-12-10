"""The `Mac` port on macOS's `ioreg`: the idle time of the whole Mac and the lock of its screen.

`ioreg -r -c IOHIDSystem -d 1 -a` prints, as a plist, the HID system with `HIDIdleTime`, the
nanoseconds since the last key or mouse input. `ioreg -n Root -d 1 -a` prints the registry's
root with `IOConsoleUsers`, one dict for each user session: the one on the console has
`kCGSSessionOnConsoleKey` true, and while its screen is locked `CGSSessionScreenIsLocked` true
and `CGSSessionScreenLockedTime`, the lock's moment in seconds since the epoch. Read on the
owner's Mac on 2026-12-10, macOS 27.2, with the screen locked: `HIDIdleTime` 3543397691375 and
`CGSSessionScreenLockedTime` 1796904114; each call took 19 to 30 ms.

A call that fails, prints no plist or holds no value is `Unread`, never an idle Mac. A session on
the console whose screen is locked with no moment is `Unread` too: the rule needs the moment. No
session on the console (a Mac at its login window) is `Unread`: no session there says whether
its screen is locked.
"""

import plistlib
import subprocess
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Annotated
from xml.parsers.expat import ExpatError

import msgspec

from lem.ports.mac import Presence, Unread

if TYPE_CHECKING:
    from collections.abc import Callable

# macOS's own `ioreg`, at its one place, so that no `PATH` of the board server's start hides it.
IOREG = "/usr/sbin/ioreg"
# The longest wait for one call: a call took 19 to 30 ms on the owner's Mac (2026-12-10), and the
# Inbox pass that reads it runs every 10 s.
WAIT_SECONDS = 2
HID = ("-r", "-c", "IOHIDSystem", "-d", "1", "-a")
ROOT = ("-n", "Root", "-d", "1", "-a")

type Words = tuple[str, ...]
type Run = Callable[[Words], bytes]


class Hid(msgspec.Struct, frozen=True):
    """The HID system: the nanoseconds since the last key or mouse input."""

    idle: Annotated[int, msgspec.Meta(ge=0)] = msgspec.field(name="HIDIdleTime")


class Session(msgspec.Struct, frozen=True):
    """A user session of `IOConsoleUsers`: whether it is on the console, whether its screen is
    locked, and since when, in seconds since the epoch."""

    on_console: bool = msgspec.field(name="kCGSSessionOnConsoleKey", default=False)
    locked: bool = msgspec.field(name="CGSSessionScreenIsLocked", default=False)
    locked_at: int | None = msgspec.field(
        name="CGSSessionScreenLockedTime", default=None
    )


class Root(msgspec.Struct, frozen=True):
    """The registry's root: its user sessions."""

    sessions: tuple[Session, ...] = msgspec.field(name="IOConsoleUsers", default=())


def ioreg(words: Words) -> bytes:
    """What `ioreg` with `words` printed; an error of `subprocess` or the system when it could
    not run, did not end in time or exited with no success."""
    done = subprocess.run(
        [IOREG, *words], capture_output=True, check=True, timeout=WAIT_SECONDS
    )
    return done.stdout


@dataclass(frozen=True, slots=True)
class Ioreg:
    """The `Mac` port through `ioreg`; a test gives its own `run`."""

    run: Run = ioreg

    def presence(self) -> Presence | Unread:
        """The idle time and the lock of this Mac now, or why they did not read."""
        idle = self.read(HID, tuple[Hid, ...])
        if isinstance(idle, Unread):
            return idle
        if not idle:
            return Unread(why="ioreg gave no idle time of the Mac")
        root = self.read(ROOT, Root)
        if isinstance(root, Unread):
            return root
        return presence_of(min(hid.idle for hid in idle), root)

    def read[Shape](self, words: Words, kind: type[Shape]) -> Shape | Unread:
        """The plist that `ioreg` with `words` printed, as `kind`, or why it did not read."""
        said = " ".join(("ioreg", *words))
        try:
            printed = self.run(words)
        except (OSError, subprocess.SubprocessError) as error:
            return Unread(why=f"{said} failed: {error}")
        try:
            return msgspec.convert(plistlib.loads(printed), type=kind)
        except (ValueError, ExpatError, msgspec.ValidationError) as error:
            return Unread(why=f"{said} gave no value: {error}")


def presence_of(nanoseconds: int, root: Root) -> Presence | Unread:
    """The Mac's idle time and the lock of the session on its console, or why the lock did not
    read."""
    idle = timedelta(microseconds=nanoseconds // 1000)
    console = [session for session in root.sessions if session.on_console]
    if not console:
        return Unread(why="ioreg gave no user session on the Mac's console")
    session = console[0]
    if not session.locked:
        return Presence(idle=idle)
    if session.locked_at is None:
        return Unread(why="ioreg gave a locked screen with no moment of its lock")
    locked_since = datetime.fromtimestamp(session.locked_at, tz=UTC)
    return Presence(idle=idle, locked_since=locked_since)
