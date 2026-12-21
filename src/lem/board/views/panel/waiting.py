"""What a task waits for, in words (`board_model.waits_for` on `main`): each thing the owner
does in it with where he answers, else what its landing waits for, else, for a queued task,
the tasks that still hold it by the queue's rule (`model/task/behind.py`), or, once its
dependencies allow its session to open, the runs that wait on the Mac, since the board's server
gives it its turn only when no checks or test runs wait in the load line and it has no hold
(`board/duties/queue.py`); the cause when the server fails to give its turn; nothing once its
session starts it. The header's fact "Waits for" and its key line say it, and a queued task's
card and large card too, which once its turn is given say the large card's head, as that key
line does (`queued_words`)."""

import re
from typing import TYPE_CHECKING, NamedTuple

from msgspec.structs import replace

from lem.app.owner import sessions
from lem.board.inputs.names import title_of
from lem.board.views import telling, words
from lem.board.views.panel import heads, pulls, shown
from lem.board.views.panel.answer import answer, dropped_before
from lem.board.views.panel.common import closed, pull_of
from lem.board.views.panel.opening import after_ready
from lem.board.views.where import fixed_of, recovery, where
from lem.model.owner import verbs
from lem.model.task import behind, first_line, first_words

if TYPE_CHECKING:
    from lem.board.views.world import Seen, World
    from lem.model.owner.looks import Rows
    from lem.records.task import Task


class Waiting(NamedTuple):
    """What the task waits for: its words, whether it is the owner's, and where he answers."""

    text: str
    yours: bool
    where: str | None = None


# What a queued task with no hold waits for once its dependencies allow its session to open
# (`board/duties/queue.py`).
RUNS_WAIT = "It starts when no checks or test runs wait on this Mac"
# The frame of a first line's wait sentence (`first_words.waits`): its start, and the end of a
# need's sentence or of his order's.
WAITS = "It waits for "
ENDS = re.compile(r"lands or is answered\.|starts it before that\.")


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
    if after_ready(world, seen):
        # The server gives no turn to a task with a hold, so its park or block says it.
        line = world.queue_failures.get(task.slug, RUNS_WAIT)
        return (
            Waiting(text=words.capital(line), yours=False)
            if task.hold is None
            else None
        )
    return Waiting(text=words.capital(starts_after(world, seen)), yours=False)


def queued_words(world: World, seen: Seen, rows: Rows) -> str | None:
    """What a queued task with dependencies and no hold waits for, as `waits_for` says it,
    else, once the server gave it its turn, its large card's head: for its card's line, that
    head and the header's key line in place of the stored lines, which can name a dependency
    that landed since; None for any other task."""
    if not queued_behind(seen.record.task):
        return None
    waiting = waits_for(world, seen, rows)
    return heads.now_head(seen) if waiting is None else waiting.text


def queued_behind(task: Task) -> bool:
    """Whether `task` is queued behind other tasks with no hold, its turn given or not: its
    read's first line then names tasks that may have ended since."""
    return task.status == "queued" and bool(task.after) and task.hold is None


def opening_of(world: World, seen: Seen) -> str | None:
    """The read's first line of the task of `seen`. For a task queued behind others, its wait
    sentence names only the tasks that still run before it, with the rest of the line kept,
    and goes once none does or while a dropped one holds it, so the line names no task that
    ended or was started again."""
    stored = shown.opening(seen.record)
    task = seen.record.task
    if stored is None or not queued_behind(task):
        return stored
    line = first_line.line_of(task, first_line.Read())
    found = wait_in(stored)
    if line is None or found is None:
        return stored
    return rewaited(stored, found, wait_of(line, still_running(world, task)))


def rewaited(stored: str, found: tuple[int, int], wait: str) -> str:
    """The stored first line with `wait` in the place `found` of its wait sentence; with
    no wait, the line with no wait sentence."""
    start, end = found
    head = stored[:start].rstrip()
    tail = stored[end:].lstrip()
    return " ".join(filter(None, (head, wait, tail)))


def wait_in(stored: str) -> tuple[int, int] | None:
    """Where the wait sentence of a stored first line starts and ends, by its own frame
    (`first_words.waits`), not by today's `after`, which a start again renames: from its last
    "It waits for " to the end of a need's sentence or of his order's; None with none."""
    start = stored.rfind(WAITS)
    end = None if start < 0 else ENDS.search(stored, start)
    return None if end is None else (start, end.end())


def still_running(world: World, task: Task) -> tuple[str, ...]:
    """The tasks that hold the queued `task` by the queue's rule; none while a dropped one
    holds it, whose words the header gives (the owner's, or its turn once none runs)."""
    records = tuple(each.record for each in world.tasks)
    holds = behind.holding(task, records)
    if any(status == behind.DROPPED for _, status in holds):
        return ()
    return tuple(slug for slug, _ in holds)


def wait_of(line: first_line.Line, after: tuple[str, ...]) -> str:
    """The wait sentence of a first line made of `line` for the tasks of `after`, as its
    task's session says it; "" with none."""
    still = replace(line, task=replace(line.task, after=after))
    return " ".join(word for word in first_words.waits(still, None) if word)


def starts_after(world: World, seen: Seen) -> str:
    """The tasks that still hold the queued task of `seen`, by the queue's own rule, each by
    its title in the order of `Task.after`."""
    *head, last = (f"“{title}”" for title in holders(world, seen))
    if not head:
        return f"it starts after {last} ends"
    listed = ", ".join(head)
    return f"it starts after {listed} and {last} end"


def holders(world: World, seen: Seen) -> list[str]:
    """The title of each task that `behind.holding` says holds the queued task of `seen`."""
    records = tuple(each.record for each in world.tasks)
    holds = behind.holding(seen.record.task, records)
    return [title_of(slug) for slug, _ in holds]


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
    """Where he answers his rows but a session's: their own place in his Inbox's thread when
    they have one (the question of what his repair should change, an answered task's
    choice), else where the task says."""
    return fixed_of(rows, seen.session) or answer(
        seen.record.task, dropped_before(rows)
    )
