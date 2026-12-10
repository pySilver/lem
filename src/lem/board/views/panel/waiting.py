"""What a task waits for, in words (`board_model.waits_for` on `main`): each thing the owner
does in it with where he answers, else what its landing waits for, else, for a queued task,
the task it starts after, or, once each task before it landed or was answered and no hold holds
it, the runs that wait on the Mac, since the board's server gives it its turn only when no
checks or test runs wait in the load line and it has no hold (`board/duties/queue.py`); the cause
when the server fails to give its turn; nothing once its session starts it. The header's fact
"Waits for" and its key line say it."""

from typing import TYPE_CHECKING, NamedTuple

from lem.app.owner import sessions
from lem.board.inputs.names import title_of
from lem.board.views import telling, words
from lem.board.views.panel import pulls
from lem.board.views.panel.answer import answer, dropped_before
from lem.board.views.panel.common import closed, pull_of
from lem.board.views.panel.opening import after_ended
from lem.board.views.where import recovery, where
from lem.model.owner import verbs

if TYPE_CHECKING:
    from lem.board.views.world import Seen, World
    from lem.model.owner.looks import Rows


class Waiting(NamedTuple):
    """What the task waits for: its words, whether it is the owner's, and where he answers."""

    text: str
    yours: bool
    where: str | None = None


# What a queued task with no hold waits for once each task before it ended
# (`board/duties/queue.py`).
RUNS_WAIT = "It starts when no checks or test runs wait on this Mac"


def waits_for(world: World, seen: Seen, rows: Rows) -> Waiting | None:
    """What the task of `seen` in `world` waits for, with the rows of what waits for the
    owner of it; None when it waits for nothing."""
    record = seen.record
    if rows:
        return Waiting(
            text=verbs_of(seen, rows), yours=True, where=answered(seen, rows)
        )
    landing = telling.waiting(record)
    if landing is not None:
        return Waiting(text=landing, yours=False)
    task = record.task
    # A queued task whose turn the server gave waits for nothing: it stays queued until its
    # session moves it.
    if (
        task.status != "queued"
        or not task.after
        or sessions.turned_of(record, seen.acts)
    ):
        return None
    if after_ended(world, seen):
        # The server gives no turn to a task with a hold, so its park or block says it.
        line = world.queue_failures.get(task.slug, RUNS_WAIT)
        return (
            Waiting(text=words.capital(line), yours=False)
            if task.hold is None
            else None
        )
    named = title_of(task.after[0])
    return Waiting(text=words.capital(f"it starts after “{named}” ends"), yours=False)


def verbs_of(seen: Seen, rows: Rows) -> str:
    """Each thing the owner does in the task, its pull requests linked."""
    record = seen.record
    pull = pull_of(record)
    said = (verbs.verb(row, record.task, record.landing) for row in rows)
    forge = pulls.forge_of(pull.url if pull else None)
    return pulls.linked("; ".join(said), forge)


def answered(seen: Seen, rows: Rows) -> str:
    """Where the owner answers: where a row of a session that is gone says first, then the
    words of his other row for the session he opens; else where his rows say."""
    task = seen.record.task
    pending = recovery(seen.record)
    if pending is not None:
        return pending
    gone = next(
        (
            row
            for row in rows
            if row.kind == "stopped" or (row.kind == "session" and not row.deaf)
        ),
        None,
    )
    if gone is None:
        return elsewhere(seen, rows)
    if len(rows) > 1:
        then = f" {elsewhere(seen, rows)}"
    else:
        then = "" if closed(task) else f" Or type /lem drop {task.slug} to end it."
    return where(seen, gone) + then


def elsewhere(seen: Seen, rows: Rows) -> str:
    """Where he answers his rows but a session's: where the task says."""
    return answer(seen.record.task, dropped_before(rows), busy=seen.busy)
