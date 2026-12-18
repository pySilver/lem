"""When to show a missing session. `gone` needs a phase that needs an agent and two minutes since
the session or task opened. `deaf` means a live session left a wake unanswered. Skip parks and
unknown liveness.

An open task needs its session for a review stop, merge read or new round. A queued task needs
it after its turn, a landed or dropped task for worktree cleanup unless the server takes it
(`model/owner/due.py`).

Show neither row during the server's front step, which sends its own wake on a stop. A plan
limit gets a chip alone since the server wakes the pane at a try.
"""

from datetime import timedelta
from typing import TYPE_CHECKING, Literal

from lem.model.landing import taker
from lem.model.owner import due
from lem.model.owner.looks import Row
from lem.model.owner.merging import RELANDS, merge_wait
from lem.records.holds import Parked

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from lem.model.owner.looks import Look, Rows, Stop
    from lem.records.base import Moment
    from lem.records.task import Task

type Need = Literal["gone", "deaf"]

DEAF: Need = "deaf"
# The time a session takes from its open to its agent, an unmeasured estimate.
GRACE = timedelta(minutes=2)
ENDED = frozenset(("landed", "answered", "dropped"))
CLEANED = frozenset(("landed", "dropped"))
# The waits of an open task's merge that its own session answers (`merging.merge_wait`).
SESSION_WAITS = frozenset(("reads", RELANDS))
# The why of the open or the wake by which the board's server gives a queued task its turn
# (`TURN` of `board/duties/queue.py`, which the model does not import).
QUEUE = "queue"


def need(look: Look, tasks: Mapping[str, Task], now: Moment) -> Need | None:
    """What the task lacks of its session now, or None."""
    task, session = look.record.task, look.session
    if session is None or isinstance(task.hold, Parked) or session.waits is not None:
        return None
    if session.live:
        return DEAF if session.unanswered and not served(look, tasks) else None
    if not needs_agent(look, tasks):
        return None
    if now - max(began(task), session.since) < GRACE:
        return None
    return "gone"


def served(look: Look, tasks: Mapping[str, Task]) -> bool:
    """Whether the task's due step is one of the front's run that the board's server takes."""
    return due.serves_front(look, tasks.values())


def began(task: Task) -> Moment:
    """When the task began to need its session: an ended task since it ended, any other
    since it opened."""
    return task.since if task.status in ENDED else task.opened


def needs_agent(look: Look, tasks: Mapping[str, Task]) -> bool:
    """Whether the task's phase needs an agent in its session now: never while its due step is
    one of the front's run that the board's server takes."""
    task = look.record.task
    if served(look, tasks):
        return False
    if task.status in ENDED:
        cleaned = task.status in CLEANED and look.worktree
        return cleaned and due.actor_of(look, tasks.values()) != taker.SERVER
    if task.status == "open":
        step = due.due_of(look)
        return (step is not None and step.step == "stop") or (
            merge_wait(look) in SESSION_WAITS
        )
    if task.status == "queued":
        return look.turned
    return True


def turned(task: Task, reached: Iterable[tuple[str, Moment]]) -> bool:
    """Whether the board's server gave the queued task its turn: a `queue` open or wake of
    its session at `Task.since` or after, of `reached`, the why and the moment of each open and
    wake of its sessions."""
    given = (at for why, at in reached if why == QUEUE)
    return any(at >= task.since for at in given)


def session_rows(look: Look, tasks: Mapping[str, Task], now: Moment) -> Rows:
    """The guard's stop that stands, else the session the task lacks; none while its session
    waits for the plan limit."""
    task, session = look.record.task, look.session
    if session is not None and session.waits is not None:
        return ()
    if look.stop is not None:
        return (stopped_row(task.slug, look.stop),)
    lacks = need(look, tasks, now)
    if lacks is None or session is None:
        return ()
    since = max(began(task), session.since)
    return (lacking_row(task.slug, since, lacks),)


def lacking_row(slug: str, since: Moment, lacks: Need) -> Row:
    """The row of a task that lacks its session: gone, or deaf to a wake-up."""
    prefix = DEAF if lacks == DEAF else "session"
    return Row(
        kind="session",
        key=f"{prefix}:{slug}",
        task=slug,
        since=since,
        deaf=lacks == DEAF,
    )


def stopped_row(slug: str, stop: Stop) -> Row:
    """The row of the guard's stop that stands."""
    return Row(
        kind="stopped",
        key=f"stopped:{slug}",
        task=slug,
        since=stop.at,
        unread=stop.unread,
        restarted=stop.restarted,
    )
