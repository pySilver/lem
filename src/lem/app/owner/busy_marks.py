"""The owner's merge mark on every task of one repository that did not end, which his "busy"
writes before its file (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, decision 2 of
the task; `model/task/merge_mark.py`). A task whose merge went its way (a merge call on record, or
a merge GitHub confirmed, `alone_word.refused`) takes no mark and no sweep: the word changes
nothing there, as his "go alone" does not (criterion 3)."""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.decisions.writing import updated
from lem.model.task import alone_word, claim, merge_mark
from lem.store import tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.busy import Busy
    from lem.records.record import Record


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


def marked(state: Path, heard: Busy) -> tuple[str, ...]:
    """Write the owner's merge mark on each task that did not end and has none; the tasks it
    marked."""
    why = merge_mark.busy_why(heard.at)
    change = partial(merge_mark.marked, why=why, at=heard.at)
    bare = tuple(filter(unmarked, going(state)))
    slugs = tuple(one.task.slug for one in bare)
    for slug in slugs:
        updated(state, slug, change)
    return slugs
