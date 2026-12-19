"""The signals that stop Lem while a process group of its own runs (`procs.start_group`): a term,
an interrupt and a hangup. The group is in a session of its own, so none of them reaches it, and
a caller that holds `trapped` stops the group before Lem ends as the signal says: a rebuild's
command (`app/landing/rebuild_run.py`) and the browser of the explainer page's picture
(`adapters/browser_picture.py`). Both wait for their group with `ended`, which stops it whole in
every end.
"""

import contextlib
import dataclasses
import signal
import subprocess
from typing import TYPE_CHECKING

from lem.kernel import procs

if TYPE_CHECKING:
    from collections.abc import Generator

# The signals that stop Lem during a process group's run.
STOPS = (signal.SIGTERM, signal.SIGINT, signal.SIGHUP)
# The waits after the term and after the kill of a group's stop, in seconds (unmeasured
# estimate).
TERM_GRACE = 5.0
KILL_GRACE = 5.0


@dataclasses.dataclass(kw_only=True, slots=True)
class Stop:
    """The first signal of `STOPS`, which goes up as `InterruptedError` once the command's group
    is known (`arm`): a signal that came while the command started, before `procs.start_group`
    gave its process back, is kept until then, since a raise there would leave the group
    running with no one to stop it. A later signal changes nothing."""

    armed: bool = False
    number: int | None = None

    def __call__(self, number: int, _frame: object) -> None:
        """Keep the first signal, and raise it at once when armed."""
        if self.number is not None:
            return
        self.number = number
        if self.armed:
            raise InterruptedError(number)

    def arm(self) -> None:
        """Raise each first signal from here on, and one kept already at once."""
        self.armed = True
        if self.number is not None:
            raise InterruptedError(self.number)


@contextlib.contextmanager
def trapped() -> Generator[Stop]:
    """While held, the signals of `STOPS` that the process does not ignore go to the `Stop` it
    gives; after, each is as before."""
    stop = Stop()
    before = {sign: signal.getsignal(sign) for sign in STOPS}
    for sign, action in before.items():
        if action != signal.SIG_IGN:
            signal.signal(sign, stop)
    try:
        yield stop
    finally:
        for sign, action in before.items():
            signal.signal(sign, action)


def stopped(proc: subprocess.Popen[bytes]) -> None:
    """Stop the whole group of `proc`; at once when it is gone already."""
    procs.stop_group(proc, TERM_GRACE, KILL_GRACE, whole_group=True)


def waited(proc: subprocess.Popen[bytes], limit: float, stop: Stop) -> int | None:
    """The exit of `proc`, or None at `limit` seconds; its group is stopped either way. `stop`
    is armed first, so a signal kept while `proc` started goes up before the wait."""
    stop.arm()
    try:
        return proc.wait(timeout=limit)
    except subprocess.TimeoutExpired:
        return None
    finally:
        stopped(proc)


def ended(proc: subprocess.Popen[bytes], limit: float, stop: Stop) -> int | None:
    """The exit of `proc`, or None at `limit` seconds, once no process of its group is left. A
    signal of `STOPS` stops the group and goes up as `InterruptedError`, one kept while `proc`
    started as soon as its group is known; one that cut the stop runs the stop again, whole."""
    try:
        return waited(proc, limit, stop)
    except InterruptedError:
        stopped(proc)
        raise
