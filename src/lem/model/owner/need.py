"""Whether a task is stuck for want of its session, so that the list says so
(`board_model.session_need` on `main`).

`gone`: the task's phase needs an agent and its newest session is gone from the terminal, two
minutes after that session or the task opened. `deaf`: its session lives and left a wake-up
unanswered. The list skips the row when it cannot tell if the session lives, and for a parked
task. An open task needs its session to restore a review stop, start the merge agent's read, or
run a new round (`relands` in `merging.py`: a read asked another round, the owner's merge stands on
a moved base, his careful word came after the proposal, or a builder closes a gap the read names).
A queued task needs one once the board's server gave it its turn (`turned`): before that, the step
is the server's, which waits for the tasks before it and for an empty load line. A landed or
dropped task needs one while its worktree is there, since its cleanup is the session's, unless the
board's server takes it by the rule of who takes a due step (`model/owner/due.py`).

While the due step is one of the front's run that the board's server takes (`front_round.py`, by
the rule of who takes a due step), the task has no `gone` and no `deaf` row: nothing waits for its
session, and a stop of the server's run sends its own wake.

A task whose session waits for the plan limit has no row of its session: no `gone`, no `deaf` and
no guard's stop. Nothing of it waits for the owner: the session waits in its own pane, and the
board's server sends it the wake line at a try. The card's chip says the wait instead.
"""

from datetime import timedelta
from typing import TYPE_CHECKING, Literal

from lem.model.landing import front_round, taker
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
# The time a session takes from its open to its agent: a guess (`GRACE_MS` on `main`,
# plan-task-4.md section 2, 2026-11-21).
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
    found = due.due_of(look)
    if found is None or found.step not in front_round.STEPS:
        return False
    facts = due.facts_of(look, tasks.values())
    return taker.actor(look.record, found, facts) == taker.SERVER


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
