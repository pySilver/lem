"""`lem task may-start` and `lem task start`: whether a task gets a lead now, and the owner's
"start SLUG now" for a queued one (`project.cmd_may_start` on `main`).

His word lifts the queue whatever it was: an order of his, a need, or a task it waited for that
was dropped. Its line keeps his words as he typed them; the task goes to `shaping` when its
interview comes next, else to `building`. A feature keeps its parts in `after`, where its
landing finds them.
"""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app import task_reads
from lem.app.tasks import parts, release
from lem.kernel import clock, errors
from lem.model.task import holds, queue, table
from lem.store import places, task_file, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.base import Moment
    from lem.records.record import Record
    from lem.records.task import Status


def may(folder: Path, slug: str) -> queue.May:
    """Whether `slug` may start now; refused with the way on when it may not."""
    state = places.workspace(folder).state
    record = release.checked(state, slug)
    named = task_file.named(state, record.task.after)
    refused = queue.start_refusal(record.task, named)
    if refused is not None:
        raise refused
    shown = task_reads.visible(state)
    return queue.May(slug=slug, running=queue.running(slug, shown))


def started(
    record: Record,
    *,
    status: Status,
    words: str,
    now: Moment,
    kept: tuple[str, ...] = (),
) -> Record:
    """The record of a queued task his word starts: no queue, no wait for his order, and
    his words in the journal's line. A feature keeps its parts in `after` (`kept`), where its
    landing finds them; a task that is no longer queued waits for none of them."""
    unqueued = replace(record, task=replace(record.task, after=kept, order=None))
    line = f'the owner\'s word: "{words}"'
    return holds.moved(unqueued, status=status, line=line, now=now)


def startable(record: Record) -> None:
    """Refuse his word over a task that is not queued, that a park or a seat's block holds, or
    that the stop after review rounds that keep leaving a must-fix holds, with its hold or with
    none (`table.unheld_stop`)."""
    task = record.task
    status = queue.started_in(task)
    held = table.held_refusal(task, status) or table.unheld_stop(record, status)
    if held is not None:
        raise held
    if task.status != "queued":
        raise errors.Refusal(
            "start",
            f"{task.slug} is {task.status}: the owner's word starts a queued task",
            f"lem task may-start {task.slug} says whether it may start",
        )


def change_of(state: Path, record: Record, status: Status, words: str) -> tasks.Change:
    """The change his word makes to the queued task of `record`, a feature's parts kept."""
    kept = parts.kept(state, record.task)
    return partial(started, status=status, words=words, now=clock.now(), kept=kept)


def start(folder: Path, slug: str, words: str) -> table.Moved:
    """His "start SLUG now": the queued task starts."""
    state = places.workspace(folder).state
    record = release.checked(state, slug)
    startable(record)
    status = queue.started_in(record.task)
    change = change_of(state, record, status, words)
    tasks.update(state, slug, change, record.revision)
    return table.Moved(slug=slug, was=record.task.status, status=status)
