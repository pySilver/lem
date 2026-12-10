"""The Mac's read through `ioreg` (`adapters/ioreg_mac.py`;
`docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`, task 1): the idle time of the whole
Mac for criterion 1 and the lock of its console's screen for criterion 2, from the plists `ioreg`
prints. The values are those read on the owner's Mac on 2026-12-10 with its screen locked. A call
that fails or gives no value is `Unread`, never an idle Mac."""

import plistlib
import subprocess
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

import pytest

from lem.adapters.ioreg_mac import HID, ROOT, Ioreg
from lem.ports.mac import Presence, Unread

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

IDLE_NS = 3543397691375
LOCKED_AT = 1796904114
OWNER = {"kCGSSessionOnConsoleKey": True, "kCGSSessionUserIDKey": 501}
LOCKED = {
    **OWNER,
    "CGSSessionScreenIsLocked": True,
    "CGSSessionScreenLockedTime": LOCKED_AT,
}


def hid(*idle: int) -> bytes:
    return plistlib.dumps([{"HIDIdleTime": each, "HIDParameters": {}} for each in idle])


def root(*sessions: Mapping[str, object]) -> bytes:
    return plistlib.dumps({"IOConsoleLocked": True, "IOConsoleUsers": list(sessions)})


def mac(idle: bytes, console: bytes) -> Ioreg:
    """An `Ioreg` whose `ioreg` prints `idle` for the HID system and `console` for the root."""
    printed: dict[tuple[str, ...], bytes] = {HID: idle, ROOT: console}
    return Ioreg(run=printed.__getitem__)


def test_a_locked_mac_gives_its_idle_time_and_the_moment_of_its_lock() -> None:
    read = mac(hid(IDLE_NS), root(LOCKED)).presence()
    assert read == Presence(
        idle=timedelta(seconds=3543, microseconds=397691),
        locked_since=datetime(2026, 12, 10, 12, 1, 54, tzinfo=UTC),
    )


def test_a_mac_in_use_gives_its_idle_time_and_no_lock() -> None:
    read = mac(hid(612_000_000_000), root(OWNER)).presence()
    assert read == Presence(idle=timedelta(seconds=612))


def test_the_session_on_the_console_is_the_one_read() -> None:
    other = {**LOCKED, "kCGSSessionOnConsoleKey": False}
    read = mac(hid(IDLE_NS), root(other, OWNER)).presence()
    assert isinstance(read, Presence)
    assert read.locked_since is None


def test_the_shortest_idle_time_of_two_hid_systems_is_the_mac_s() -> None:
    read = mac(hid(IDLE_NS, 5_000_000_000), root(OWNER)).presence()
    assert read == Presence(idle=timedelta(seconds=5))


def failed(error: Exception) -> Callable[[tuple[str, ...]], bytes]:
    def run(words: tuple[str, ...]) -> bytes:
        raise error

    return run


@pytest.mark.parametrize(
    "error",
    [
        FileNotFoundError(2, "No such file or directory", "/usr/sbin/ioreg"),
        subprocess.CalledProcessError(1, ["/usr/sbin/ioreg"]),
        subprocess.TimeoutExpired(["/usr/sbin/ioreg"], 2),
    ],
)
def test_an_ioreg_that_fails_is_unread(error: Exception) -> None:
    read = Ioreg(run=failed(error)).presence()
    assert isinstance(read, Unread)
    assert read.why.startswith("ioreg -r -c IOHIDSystem")


@pytest.mark.parametrize(
    ("idle", "console"),
    [
        (b"", root(LOCKED)),
        (b"<?xml version='1.0'?><plist", root(LOCKED)),
        (hid(), root(LOCKED)),
        (plistlib.dumps([{"HIDParameters": {}}]), root(LOCKED)),
        (plistlib.dumps([{"HIDIdleTime": -1}]), root(LOCKED)),
        (hid(IDLE_NS), b""),
        (hid(IDLE_NS), root()),
        (hid(IDLE_NS), root({**OWNER, "kCGSSessionOnConsoleKey": False})),
        (hid(IDLE_NS), root({**OWNER, "CGSSessionScreenIsLocked": True})),
        (hid(IDLE_NS), root({**LOCKED, "CGSSessionScreenLockedTime": "soon"})),
    ],
    ids=[
        "nothing printed",
        "a broken plist",
        "no HID system",
        "no idle time",
        "a negative idle time",
        "no root printed",
        "no user session",
        "no session on the console",
        "a lock with no moment",
        "a lock whose moment is no number",
    ],
)
def test_an_ioreg_that_gives_no_value_is_unread(idle: bytes, console: bytes) -> None:
    read = mac(idle, console).presence()
    assert isinstance(read, Unread)
    assert read.why
