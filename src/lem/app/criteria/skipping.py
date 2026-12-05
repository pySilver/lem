"""`lem criteria skip`: the skip of the personas' read of the criteria, or the skip taken back
(`model/criteria/skip.py`); a skip in a task that goes alone reads the owner's word on the
machine from Lem's home folder (`app/tasks/alone_read.py`)."""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.criteria import where
from lem.app.decisions.writing import Change, written
from lem.app.tasks import alone_read
from lem.kernel import clock
from lem.model.criteria import skip
from lem.records.journal.task import CriteriaNoted

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.criteria import Criteria
    from lem.records.record import Record


def skipping(word: skip.Word, record: Record) -> tuple[Change, Criteria]:
    """The word on the skip, on the record as it is; a new skip is a line of the journal, a
    repeat of one that stands is none."""
    now = clock.now()
    task = skip.skipped(record.task, word, now, alone_read.word())
    journal = record.journal
    if word == "yes" and record.task.criteria.skip != "yes":
        journal = (*journal, CriteriaNoted(at=now, event="skip-yes"))
    return partial(replace, task=task, journal=journal), task.criteria


def skipped(folder: Path, slug: str, word: skip.Word) -> Criteria:
    """`lem criteria skip SLUG yes|no`."""
    here = where.acting_of(folder, slug)
    return written(here.workspace.state, slug, partial(skipping, word))
