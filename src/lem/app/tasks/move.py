"""`lem task move`: a task to a status, by the table of statuses (the design's part 3).

The table refuses a move of an ended task, a lead's move over a task with its landing, a move
over a park, a seat's block or the stop after review rounds that keep leaving a must-fix, and a
move the table does not have; the write (`move_write.moved`) checks the holds and the stop again
on the record it reads. A drop goes through `app/tasks/drop.py`, under the landing's step lock,
and the drop of a feature drops its parts first (`app/tasks/drop_feature.py`).
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.tasks import drop_feature, move_state, release
from lem.kernel import clock
from lem.model.task import ending, move_write, spans, table
from lem.store import places, task_file, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.kernel.envelope import Envelope
    from lem.records.base import Moment
    from lem.records.record import Record
    from lem.records.task import Status


def change(
    record: Record, *, status: Status, line: str, start_over: str | None, now: Moment
) -> Record:
    """The move as one change of the record: the landing started over first, when asked."""
    if start_over is not None:
        record = ending.started_over(record, start_over)
        record = spans.ended_if_open(record, "review", now)
        line = ending.start_over_line(start_over)
    return move_write.moved(record, status=status, line=line, now=now)


def checked(where: places.Workspace, record: Record, status: Status) -> None:
    """Refuse an `answered` with no report to show."""
    if status != "answered":
        return
    report = places.task_folder(where.state, record.task.slug) / "investigation.md"
    refused = ending.answer_refusal(record.task, report=report.is_file())
    if refused is not None:
        raise refused


def moved(
    folder: Path,
    slug: str,
    status: Status,
    lines: tuple[str, ...],
    start_over: str | None = None,
) -> table.Moved | Envelope:
    """Move the task `slug` to `status`, with the stage's lines; the drop of a feature gives
    its line for the owner too."""
    where = places.workspace(folder)
    line = "; ".join(lines) or status
    if status == "dropped":
        return drop_feature.feature_dropped(where, slug, line)
    record = release.checked(where.state, slug)
    refused = table.refusal(record.task, status, start_over) or table.gate(
        record, status, task_file.named(where.state, record.task.after)
    )
    if refused is not None:
        raise refused
    checked(where, record, status)
    write = partial(
        move_state.changed,
        move=partial(
            change, status=status, line=line, start_over=start_over, now=clock.now()
        ),
        worktree=move_state.gathered(where, slug),
    )
    tasks.update(where.state, slug, write, record.revision)
    return table.Moved(slug=slug, was=record.task.status, status=status)
