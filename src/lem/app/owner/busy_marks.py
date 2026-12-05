"""The owner's merge mark on every task of one repository that did not end, which his "busy"
writes before its file (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, decision 2 of
the task; `model/task/merge_mark.py`). A task whose merge went its way (a merge call on record, or
a merge GitHub confirmed, `alone_word.refused`) takes no mark and no sweep: the word changes
nothing there, as his "go alone" does not (criterion 3). Nor does a task whose "with me" is newer
than the "busy", which a "busy" heard late from a joined machine meets: the newer word wins, so
the task takes no mark and its merge stays as for any task he was with
(`docs/plans/2026-12-05-go-alone-review-fixes.md`, criterion 4). That is read again on the record
the locked write changes, so a "with me" written after the list of the tasks still wins."""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.decisions.writing import committed
from lem.model.owner import alone
from lem.model.task import alone_word, claim, merge_mark
from lem.store import tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.decisions.writing import Change
    from lem.records.busy import Busy
    from lem.records.record import Record
    from lem.records.task import Task


def going(state: Path) -> tuple[Record, ...]:
    """The records of the tasks that did not end and whose merge did not go its way."""
    return tuple(
        one
        for one in tasks.every(state)
        if one.task.status not in claim.ENDED and alone_word.refused(one) is None
    )


def unmarked(record: Record) -> bool:
    """Whether the task has no merge mark of the owner's."""
    return record.task.owner_review is None


def with_him(task: Task, heard: Busy) -> bool:
    """Whether the owner's "with me" on the task is newer than his "busy" `heard`, which then
    does not reach it (`alone.busy_holds`)."""
    return task.mode == "with-owner" and not alone.busy_holds(task, heard)


def markable(record: Record, heard: Busy) -> bool:
    """Whether the "busy" `heard` marks the task: it has no mark, and no newer "with me"."""
    return unmarked(record) and not with_him(record.task, heard)


def marking(record: Record, *, heard: Busy) -> tuple[Change, bool]:
    """The write of the mark on the record as it is, and whether it marks the task; the record
    as it is for a task that has a mark or a "with me" newer than `heard`."""
    if not markable(record, heard):
        return (lambda same: same), False
    why = merge_mark.busy_why(heard.at)
    return partial(merge_mark.marked, why=why, at=heard.at), True


def marked_one(state: Path, slug: str, heard: Busy) -> bool:
    """Write the mark of the "busy" `heard` on the task `slug`, read again under its lock;
    whether it marked the task."""
    return committed(state, slug, partial(marking, heard=heard))[1]


def marked(state: Path, heard: Busy) -> tuple[str, ...]:
    """Write the owner's merge mark on each task that did not end and has none, but a task whose
    "with me" is newer than `heard`; the tasks it marked."""
    bare = filter(partial(markable, heard=heard), going(state))
    slugs = tuple(one.task.slug for one in bare)
    return tuple(slug for slug in slugs if marked_one(state, slug, heard))
