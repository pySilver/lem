"""The move of a talk's open questions in the session (its lines and its criteria) to the Inbox
while the owner is away from the Mac: the board server's own step at each pass of a workspace's
Inbox turn (`docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`, task 3, and its
decisions 14 and 15).

The step runs first in the pass, before any call of the look (`reconcile.py`), so that no other
call spends its time, and whether or not the Inbox runs, so that a move the Inbox cannot take
shows its failure. It acts on each task that has a live session: the asks' step of the look acts
on a task with none (`asks.py`, `one`). For such a task, in the order of the look:

- a moved ask the Inbox has not taken is withdrawn unsent when the owner is back at the Mac, or
  when no question it carries still waits (`moving.withdrawn_unsent`); a moved ask withdrawn
  before its receipt is sent again with its key (`moved.held_back`), whose receipt puts its
  withdrawal due;
- while the owner is away, a task that runs with him and whose session this Mac shows (another
  Mac that presents it may have him in front of it) moves the open questions of its session in
  one moved ask (`moving.sent`): frozen when it has none, sent as the server, and its receipt
  written, which moves the questions. A send that fails leaves the moved ask on record with no
  receipt and every question in the session, and the next pass sends it again with its key;
- each stop and withdrawal its asks owe runs while one is due, once a moved ask of it has its
  receipt, so the page over the session closes, and a stop that failed runs again at the next
  pass.

After each receipt the step wakes the session once with `lem: SLUG inbox`, whether a page ran or
not, so that the session hears of the move; a wake agterm did not take is not sent again
(decision 15). A task the pass has no time left for fails as a move the Inbox did not take, and
the next pass takes the tasks in the same order (decision 14).
"""

import time
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from lem.addons.inbox import away_read
from lem.app.asks import due, moving, send
from lem.kernel.errors import Fault, Refusal
from lem.model.asks import made, moved, moved_unsent
from lem.model.owner import alone
from lem.model.owner.need import ENDED
from lem.ports.mac import Presence
from lem.records.holds import ReleaseHold
from lem.store import tasks

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.model.owner.looks import Look
    from lem.ports.plannotator_messages import Effects
    from lem.records.asks import Ask
    from lem.records.base import Moment
    from lem.records.task import Task

# The Inbox's port, and why the Inbox does not run, None while it runs.
type Served = tuple[Effects, str | None]
FAILED = "The questions of {0} could not move to the Inbox: {1}"
LATE = "the pass had no time left for it, and the next pass tries again"
DEAF = "The session of {0} did not hear that its questions moved to the Inbox: {1}"


@dataclass(slots=True, kw_only=True)
class Mover:
    """One workspace's pass of the move: its state folder, its moment, its address on the
    owner's tailnet (`space`), the Mac's read, the Inbox (`inbox`, read at its first need),
    whether this Mac shows the live session of a task (`shown`), the wake of a task's session,
    and the moment (`time.monotonic`) after which it makes no move; then what it did: the log
    line of each move, and each task's problem lines."""

    state: Path
    now: Moment
    space: str | None
    mac: away_read.Away
    inbox: Callable[[], Served]
    shown: Callable[[str], bool]
    wake: Callable[[str], bool]
    until: float
    moved: list[str] = field(default_factory=list)
    problems: dict[str, list[str]] = field(default_factory=dict)

    def problem(self, slug: str, line: str) -> None:
        """Keep `line` as a problem of the task `slug` in this pass."""
        self.problems.setdefault(slug, []).append(line)


def wanted(look: Look) -> bool:
    """Whether the step acts on the task of `look`: it did not end, its session lives, and a
    question of its talk waits in the session, or a move took some of its questions before."""
    task = look.record.task
    session = look.session
    if task.status in ENDED or isinstance(task.hold, ReleaseHold):
        return False
    if session is None or not session.live:
        return False
    return movable(task) or any(ask.moved_from for ask in task.asks)


def movable(task: Task) -> bool:
    """Whether a move would carry questions of the task now: it runs with the owner, questions
    wait in its session, and no moved ask the Inbox took still waits."""
    if alone.alone(task).alone or not moved.carried(task):
        return False
    found = moved.waiting(task)
    return found is None or found.receipt is None


def passed(mover: Mover, looks: tuple[Look, ...]) -> None:
    """Act on each task of `looks` in their order."""
    for look in looks:
        one(mover, look.record.task.slug)


def one(mover: Mover, slug: str) -> None:
    """The step for the task `slug`: the moved ask it has not sent, the move, the effects due;
    each failure is a problem line of the task, and the rest goes on."""
    try:
        moving_of(mover, slug)
    except (Refusal, Fault) as error:
        mover.problem(slug, FAILED.format(slug, why_of(error)))
    try:
        owed(mover, slug)
    except (Refusal, Fault) as error:
        mover.problem(slug, f"{slug}: {why_of(error)}")


def moving_of(mover: Mover, slug: str) -> None:
    """The moved ask the task has not sent, then the move."""
    unsent(mover, slug)
    moved_now(mover, slug)


def why_of(error: Refusal | Fault) -> str:
    """The words of a failure, as one line."""
    said = error.why if isinstance(error, Refusal) else str(error)
    return " ".join(said.split())


def unsent(mover: Mover, slug: str) -> None:
    """Withdraw the task's moved ask the Inbox has not taken when the owner is back or no
    question it carries waits, then send each moved ask withdrawn before its receipt again
    with its key."""
    where = (mover.state, slug)
    task = tasks.read(*where).task
    pending = moved.pending(task)
    if pending is not None:
        back = mover.mac.back()
        if back or moved_unsent.stale(task, pending):
            task = moving.withdrawn_unsent(where, mover.now, back=back).task
    for ask in filter(moved.held_back, task.asks):
        resent(mover, slug, ask)


def resent(mover: Mover, slug: str, ask: Ask) -> None:
    """Send the moved ask `ask`, withdrawn before its receipt, again with its key; a send that
    fails is a problem line of its own, which names the task, since its questions wait in the
    session."""
    port, _ = mover.inbox()
    try:
        send.sent(port, (mover.state, slug), ask, made.SERVER, mover.now)
    except (Refusal, Fault) as error:
        mover.problem(slug, f"{slug}: {why_of(error)}")


def due_now(mover: Mover, task: Task) -> bool:
    """Whether the task's questions move in this pass: a move would carry some, the owner is
    away, and this Mac shows the task's session."""
    if not movable(task) or not mover.mac.away():
        return False
    return mover.shown(task.slug)


def moved_now(mover: Mover, slug: str) -> None:
    """Move the open questions of the task's session while the owner is away and this Mac shows
    the session; refused when the Inbox does not run or the pass has no time left."""
    where = (mover.state, slug)
    if not due_now(mover, tasks.read(*where).task):
        return
    port, why = mover.inbox()
    if why is not None:
        raise Refusal(
            "inbox-move", why, "the next pass of the board server tries again"
        )
    if time.monotonic() >= mover.until:
        raise Refusal(
            "inbox-move", LATE, "the next pass of the board server tries again"
        )
    ask = moving.sent(port, where, mover.now, mover.space)
    if ask is None or ask.receipt is None:
        return
    told(mover, slug, len(ask.questions))


def told(mover: Mover, slug: str, count: int) -> None:
    """The log line of the move of `count` questions of `slug`, and the wake of its session."""
    found = mover.mac.presence()
    if isinstance(found, Presence):
        said = away_read.said_of(found, mover.now)
        mover.moved.append(away_read.moved_line(slug, count, said))
    try:
        mover.wake(slug)
    except (Refusal, Fault) as error:
        mover.problem(slug, DEAF.format(slug, why_of(error)))


def moved_in(ask: Ask) -> bool:
    """Whether `ask` is a moved ask the Inbox took."""
    return bool(ask.moved_from) and ask.receipt is not None


def owed(mover: Mover, slug: str) -> None:
    """Run each stop and withdrawal the task's asks owe, once a moved ask of it has its
    receipt; each that failed is a problem line, and stays due for the next pass."""
    asks = tasks.read(mover.state, slug).task.asks
    owes = any(ask.due for ask in asks)
    if not owes or not any(map(moved_in, asks)):
        return
    port, _ = mover.inbox()
    for line in due.ran(mover.state, slug, port):
        mover.problem(slug, f"{slug}: {line}")
