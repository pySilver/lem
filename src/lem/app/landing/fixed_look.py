"""One look of `lem land run` (`fixed_run.py`): the record, the world and the due step with who
takes it and, for a start, base or checks, why it needs a judgment (`model/landing/fixed.py`),
once no step holds the task's lock.

A step that holds the lock (a run of the checks that a session before this one started, or a
step a session runs by hand) is waited for, each LOOK seconds, for as long as it lives: the
command runs in the background, and its end is what the session hears.
"""

import dataclasses
import time
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import frame, step_release
from lem.app.landing.world import gather
from lem.kernel import clock
from lem.model.landing import fixed, phases, taker
from lem.store import places, steps

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.model.landing.world import Due, World
    from lem.records.record import Record

# How often it looks whether a step that holds the lock, or the processes a run of the checks
# left (`fixed_run.left`), are gone, in seconds: the gate's own look (`checks_gate.LOOK`).
LOOK = 15.0
TAKES = "the session takes it"


@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)
class Pause:
    """The command's clock in seconds and its pause; a test gives its own."""

    now: Callable[[], float] = time.monotonic
    sleep: Callable[[float], None] = time.sleep


@dataclasses.dataclass(kw_only=True, slots=True)
class Driver:
    """One run of the command: the task's workspace and slug, the pause, the steps it took, and
    whether its next look fetches origin (the first does; a step fetches itself)."""

    workspace: places.Workspace
    slug: str
    pause: Pause
    ran: list[str] = dataclasses.field(default_factory=list)
    fetch: bool = True

    def looked(self) -> tuple[Record, Due, bool]:
        """The record and the due step with who takes it, once no step holds the task's lock,
        and whether the command may take it (`taking`)."""
        self.held()
        record = step_release.observed(self.workspace.state, self.slug)
        ports = frame.bound(self.workspace)
        world = gather(ports, self.workspace, record, clock.now(), fetch=self.fetch)
        self.fetch = False
        return (record, *taking(record, world))

    def held(self) -> None:
        """Wait while a step holds the task's lock."""
        lock = places.task_folder(self.workspace.state, self.slug) / steps.LOCK
        while steps.holder_of(lock) is not None:
            self.pause.sleep(LOOK)


def taking(record: Record, world: World) -> tuple[Due, bool]:
    """The due step with who takes it, and whether the command may take it: a start, base or
    checks of the fixed kind; one that needs a judgment says why after its own why."""
    facts = taker.Facts(feature=world.feature is not None)
    due = taker.taken(record, phases.due(record, world), facts)
    if due.step not in fixed.STEPS:
        return due, False
    why = fixed.judged(record, world, due.step)
    if why is None:
        return due, True
    said = f"{due.why}; {TAKES}: {why}"
    return replace(due, why=said), False
