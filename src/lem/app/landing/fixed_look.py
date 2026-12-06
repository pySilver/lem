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

from lem.app.landing import frame, step_release
from lem.app.landing.world import gather
from lem.kernel import clock
from lem.model.landing import fixed
from lem.store import places, steps

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.model.landing.world import Due
    from lem.records.journal.landing import CheckEnd
    from lem.records.record import Record

# How often it looks whether a step that holds the lock is gone, in seconds: the gate's own
# look (`checks_gate.LOOK`).
LOOK = 15.0


@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)
class Pause:
    """The command's pause, in seconds; a test gives its own."""

    sleep: Callable[[float], None] = time.sleep


@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)
class Look:
    """One look: the record, the due step with who takes it, whether the command may take it,
    and the end of the checks that holds the task (`fixed.holding`)."""

    record: Record
    due: Due
    takes: bool
    held: CheckEnd | None


@dataclasses.dataclass(kw_only=True, slots=True)
class Driver:
    """One run of the command: the task's workspace and slug, the pause, the owner's word to go
    on after his stop, the board's address of the task's thread, the steps it took, whether its
    next look fetches origin (the first does; a step fetches itself), and the line for the
    owner: of the run of the checks it took, or of the block a step wrote."""

    workspace: places.Workspace
    slug: str
    pause: Pause
    go_on: bool = False
    link: str | None = None
    ran: list[str] = dataclasses.field(default_factory=list)
    fetch: bool = True
    say: str | None = None

    def looked(self) -> Look:
        """The record and the due step with who takes it, once no step holds the task's lock,
        whether the command may take it, and the end of the checks that holds the task
        (`fixed.taking`, `fixed.holding`)."""
        self.held()
        record = step_release.observed(self.workspace.state, self.slug)
        ports = frame.bound(self.workspace)
        world = gather(ports, self.workspace, record, clock.now(), fetch=self.fetch)
        self.fetch = False
        due, takes = fixed.taking(record, world, go_on=self.go_on)
        return Look(
            record=record, due=due, takes=takes, held=fixed.holding(record, world)
        )

    def held(self) -> None:
        """Wait while a step holds the task's lock."""
        lock = places.task_folder(self.workspace.state, self.slug) / steps.LOCK
        while steps.holder_of(lock) is not None:
            self.pause.sleep(LOOK)
