"""The stop of a page's program, and the wait for its end, by its process id.

A page's program is the leader of a process group of its own (`plannotator_process`), so its
stop goes to the group. The process this command of Lem started is reaped through its `Popen`;
a page an earlier command opened is looked at by its id alone.
"""

import os
import signal
import subprocess
import time

type Held = subprocess.Popen[bytes] | None

# How often a wait looks again, in seconds.
POLL = 0.05
# The waits after the term and after the kill of a page's group, in seconds (an unmeasured
# estimate; Plannotator exits 143 on a term).
STOP_GRACES = ((signal.SIGTERM, 5), (signal.SIGKILL, 1))


def alive(pid: int, held: Held) -> bool:
    """Whether the page's program still runs; `held` is its process when this one started
    it."""
    if held is not None:
        return held.poll() is None
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def gone(pid: int, held: Held, seconds: float) -> bool:
    """Whether the program ended within `seconds`."""
    deadline = time.monotonic() + seconds
    while alive(pid, held):
        if time.monotonic() >= deadline:
            return False
        time.sleep(POLL)
    return True


def stop(pid: int, held: Held) -> None:
    """End the page's group: a term, a wait for its exit, then a kill of what is left."""
    for sign, grace in STOP_GRACES:
        try:
            os.killpg(pid, sign)
        except ProcessLookupError, PermissionError:
            return
        if gone(pid, held, grace):
            return
