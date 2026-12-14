"""`lem task read`: the read of a request on the record of a task that is shaping or queued, its
queue and what waits for the owner (`model/task/read.py`), and the first line its session says.

The place of the question of a hold the read puts (the session in a talk, the Inbox otherwise) is
read in the same write (`model/asks/place.py`, `hold_placed`).

The read of the tasks its queue names and the write that names them run under the workspace lock
(`store/workspace.py`), which the hourly prune holds over its last check of what a live step needs
and the rename of an ended task's folder: either the read writes first and the prune sees the queue
wait for the task, or the prune moves the task out first and the read is refused with no task.
The lock comes before the task's lock, which `tasks.update` takes inside it.
"""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.tasks import alone_read, first_line, read_checks, read_facts, release
from lem.kernel import clock
from lem.model.task import first_line as opening
from lem.model.task import read as reading
from lem.store import places, tasks, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.base import Moment
    from lem.records.record import Record
    from lem.records.task import Shape


def shaped(
    folder: Path,
    slug: str,
    shape: Shape,
    queue: reading.Queue,
    *,
    owner_wrote: bool = False,
) -> Record:
    """Record the read of the task `slug`, with what it keeps of the read before
    (`read_facts.shape_of`), and give its record as written; the read of the tasks it names and
    its write hold the workspace lock."""
    where = places.workspace(folder)
    record = release.checked(where.state, slug)
    with workspace.held(where.state):
        parts = read_checks.checked(where, record, queue)
        words = first_line.gathered(where, record.task)
        whole = read_facts.shape_of(
            where, record, shape, (queue, parts), owner_wrote=owner_wrote
        )
        return tasks.update(
            where.state,
            slug,
            partial(
                read_with_line, shape=whole, ask=(queue, parts, clock.now(), words)
            ),
            record.revision,
        )


def read_with_line(
    record: Record,
    *,
    shape: Shape,
    ask: tuple[reading.Queue, reading.Parts, Moment, opening.Read],
) -> Record:
    """Write the shape and the first line made from the same read, the feature's parts
    kept in its `after`, and the place of the hold it puts."""
    queue, parts, now, words = ask
    done = reading.read(record, shape=shape, queue=queue, now=now, parts=parts)
    done = alone_read.hold_placed(record.task, done)
    return with_line(done, words)


def with_line(done: Record, words: opening.Read) -> Record:
    """Keep the line of the shape as read, before the task moves again."""
    task = done.task
    line = opening.line_of(task, words)
    first = opening.composed(line, None) if line else None
    shape = None if task.shape is None else replace(task.shape, first_line=first)
    return replace(
        done,
        task=replace(task, shape=shape),
        journal=first_line.with_opening(done, first),
    )
