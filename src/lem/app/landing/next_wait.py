"""`lem land next SLUG --wait`: the one background command of a task's session while the board
server takes the task's start, base and checks (`board/duties/landing.py`). Its end starts the
session's next turn, so no wake of the mailbox is needed for those steps, and none can be lost.

It only reads: each LOOK seconds the task's record and the holder of its step lock, and, when
either changed, the due step from the record and the world as git holds it now, with no fetch
(`next.due_with`). While that step is a start, a base or the checks that the rule gives the
server (`model/landing/taker.py`), it waits. Then it prints what `lem land next` prints: the
session's step, the owner's, a rest, or the end of the task. It starts the board server, as
each `lem` command does, when none runs.

Two ends leave the step the server's, and say why in `say`, with the step's own command as
`next`, which the session then runs itself under the same locks (`next.yours`): no board server
runs on this machine (`LEM_SERVE=off`, or none lives SERVER_SECONDS after its start), or the
step stays due with no write of the record and no holder of its step lock for STALL_SECONDS: a
refusal of the server's that the record does not show, or a server that does not take it.
"""

import dataclasses
import time
from typing import TYPE_CHECKING

from lem.app.landing import next as next_step
from lem.app.landing import step_release
from lem.model.landing import fixed, taker
from lem.store import places, steps

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.kernel.envelope import Envelope
    from lem.model.landing.world import Due
    from lem.records.record import Record

# How often the wait looks, in seconds: the gate's own look (`checks_gate.LOOK`).
LOOK = 15.0
# How long a server's step may stay due with nothing that moves, in seconds. A guess
# (2026-12-02): two of the server's retries (`board/duties/memory.RETRY_SECONDS`) after a
# refusal that writes nothing.
STALL_SECONDS = 600.0
# How long a server that was started may take to live, in seconds. A guess (2026-12-02): a
# server starts in a few seconds.
SERVER_SECONDS = 60.0


@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)
class Server:
    """What the wait reads of the machine: whether a board server may start on it, whether one
    lives, the start that each `lem` command makes, and the wait's clock in seconds and its
    pause; a test gives its own."""

    may_start: bool
    lives: Callable[[], bool]
    start: Callable[[], None]
    now: Callable[[], float] = time.monotonic
    sleep: Callable[[float], None] = time.sleep


@dataclasses.dataclass(kw_only=True, slots=True)
class Seen:
    """What the wait saw last: the record's revision and the lock's holder, since when, the due
    step and whether the merge squashes, and since when no server lives."""

    since: float
    mark: tuple[int, object] | None = None
    due: Due | None = None
    squash: bool = True
    dead: float | None = None


@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)
class Waiting:
    """One wait: the task's workspace and slug, and the machine."""

    workspace: places.Workspace
    slug: str
    server: Server


def waited(folder: Path, slug: str, server: Server) -> Envelope:
    """Wait while the server takes the task's due start, base or checks; then what `lem land
    next` prints."""
    wait = Waiting(workspace=places.workspace(folder), slug=slug, server=server)
    seen = Seen(since=server.now())
    while True:
        said = looked(wait, seen)
        if said is not None:
            return said
        server.sleep(LOOK)


def looked(wait: Waiting, seen: Seen) -> Envelope | None:
    """One look: what the wait prints when it ends now, else None."""
    record = step_release.observed(wait.workspace.state, wait.slug)
    lock = places.task_folder(wait.workspace.state, wait.slug) / steps.LOCK
    holder = steps.holder_of(lock)
    due = refreshed(wait, seen, record, (record.revision, holder))
    if due.actor != taker.SERVER or due.step not in fixed.STEPS:
        return next_step.said(record, due, squash=seen.squash)
    why = stuck(seen, wait.server, held=holder is not None)
    return None if why is None else next_step.yours(record, due, why)


def refreshed(
    wait: Waiting, seen: Seen, record: Record, mark: tuple[int, object]
) -> Due:
    """The due step, looked at again when the record's revision or the lock's holder (`mark`)
    changed since the last look."""
    if seen.due is not None and mark == seen.mark:
        return seen.due
    due, squash = next_step.due_with(wait.workspace, record, fetch=False)
    seen.due = due
    seen.squash = squash
    seen.mark = mark
    seen.since = wait.server.now()
    return due


def stuck(seen: Seen, server: Server, *, held: bool) -> str | None:
    """Why the session takes the server's step itself: no board server runs, or the step stayed
    due with nothing that moved; else None, and the wait goes on."""
    now = server.now()
    if not server.may_start:
        return "no board server runs on this machine (LEM_SERVE=off)"
    if server.lives():
        seen.dead = None
    else:
        server.start()
        seen.dead = now if seen.dead is None else seen.dead
        if now - seen.dead >= SERVER_SECONDS:
            return "no board server runs on this machine, and none started"
    if not held and now - seen.since >= STALL_SECONDS:
        minutes = int(STALL_SECONDS // 60)
        return f"the board server did not take the step in {minutes} minutes"
    return None
