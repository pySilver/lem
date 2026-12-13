"""One look of `lem land run` (`fixed_run.py`): the record, the world and the due step with who
takes it by the rule of `model/landing/taker.py`, with the facts of the front's run read beside the
world (`front_proof.py`), and, for a step the command takes, why it needs a judgment
(`model/landing/fixed.py`), once no step holds the task's lock.

A step that holds the lock (a run of the checks that a session before this one started, or a
step a session runs by hand) is waited for, each LOOK seconds, for as long as it lives: the
command runs in the background, and its end is what the session hears.
"""

import dataclasses
import time
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import explainer_end, frame, front_proof, step_release
from lem.app.landing.world import gather
from lem.app.tasks import where
from lem.kernel import clock
from lem.model.landing import fixed, front_round, phases
from lem.store import places, steps

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.model.landing.world import Due, World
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
    the end of the checks that holds the task (`fixed.holding`), and the facts of the rule of
    the front's run it read (`seen`, the proof of the same change among them)."""

    record: Record
    due: Due
    takes: bool
    held: CheckEnd | None
    seen: front_round.Seen = dataclasses.field(default_factory=front_round.Seen)


@dataclasses.dataclass(kw_only=True, slots=True)
class Driver:
    """One run of the command: the task's workspace and slug, the pause, the owner's word to go
    on after his stop, the board's address of the task's thread, the steps it took, whether its
    next look fetches origin (the first does; a step fetches itself), and the line for the
    owner: of the run of the checks it took, or of the block a step wrote. `front` is the board
    server's run at the front of the merge line (`lem land run --front`), which takes only the
    steps the rule of the front's run gives the server, and `copied` the tip whose page it
    copied, which a stop before its proposal removes (`front_end.py`)."""

    workspace: places.Workspace
    slug: str
    pause: Pause
    go_on: bool = False
    link: str | None = None
    ran: list[str] = dataclasses.field(default_factory=list)
    fetch: bool = True
    say: str | None = None
    front: bool = False
    copied: str | None = None

    def looked(self) -> Look:
        """The record and the due step with who takes it, once no step holds the task's lock,
        whether the command may take it, and the end of the checks that holds the task
        (`fixed.taking`, `fixed.holding`)."""
        self.held()
        record = step_release.observed(self.workspace.state, self.slug)
        world = self.world_of(record)
        seen = self.seen_of(record, world)
        due, takes = fixed.taking(
            record, world, go_on=self.go_on, seen=seen, server=self.front
        )
        return Look(
            record=record,
            due=due,
            takes=takes,
            held=fixed.holding(record, world),
            seen=seen,
        )

    def world_of(self, record: Record) -> World:
        """The world of the task now; only the first look fetches origin."""
        ports = frame.bound(self.workspace)
        world = gather(ports, self.workspace, record, clock.now(), fetch=self.fetch)
        self.fetch = False
        return world

    def seen_of(self, record: Record, world: World) -> front_round.Seen:
        """The facts of the rule of the front's run, the proof of the same change read in the
        task's worktree (`front_proof.py`); for the server's run with the page due, whether the
        page of the tip proposed before stands now, its authority carrying
        (`explainer_end.stands_now`)."""
        path = where.worktree(self.workspace, self.slug)
        seen = front_proof.seen(frame.bound(self.workspace).git, path, record, world)
        if not self.front or phases.due(record, world).step != "explainer":
            return seen
        return replace(seen, page=explainer_end.stands_now(self.workspace, record))

    def held(self) -> None:
        """Wait while a step holds the task's lock."""
        lock = places.task_folder(self.workspace.state, self.slug) / steps.LOCK
        while steps.holder_of(lock) is not None:
            self.pause.sleep(LOOK)


def refused_now(context: frame.Context, driver: Driver, *, page: bool) -> str | None:
    """Why the command may not take the due step under its lock, from the record and the world
    of that moment: another takes it by the rule of who takes it, with the proof of the same
    change read again there and whether the page stands as the look before it found (`page`),
    or it needs a judgment or the owner; None when it may."""
    record, world = context.record, context.world
    seen = front_proof.seen(context.ports.git, context.worktree, record, world)
    due, takes = fixed.taking(
        record,
        world,
        go_on=driver.go_on,
        seen=replace(seen, page=page),
        server=driver.front,
    )
    return None if takes else due.why
