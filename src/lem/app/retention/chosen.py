"""Which tasks of one read the cut takes: each that landed, was answered or was dropped, whose
cleanup ran, that is young by `state.keep_days` (the fold takes an old one), and whose record
has no entry and no change of status after the quiet cutoff.

The cleanup ran when the landing's due step is `done` (`model/landing/phases.py`, `settled`),
which it is only for the landing phase `ended` that `app/landing/clean.py` writes. While the
cleanup is due the step is `clean`, and such a task keeps every file: a drop or an answer with
no landing too, which the fold at `state.keep_days` takes as any old task. The sessions and the
files of a chosen task are read under its lock (`cut.py`).
"""

from typing import TYPE_CHECKING

from lem.model.landing import phases
from lem.store.retention import rules

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.record import Record
    from lem.store.retention.run import Found

YOUNG = "young"
DONE = "done"


def chosen(found: Found, quiet: datetime) -> list[Record]:
    """The records of `found` whose task the cut takes, quiet since `quiet`."""
    pairs = zip(found.records, found.calls, strict=True)
    young = (record for record, call in pairs if call == YOUNG)
    return [record for record in young if due(record, quiet)]


def due(record: Record, quiet: datetime) -> bool:
    """Whether the task ended, its cleanup ran, and its record is quiet since `quiet`."""
    if record.task.status not in rules.ENDED:
        return False
    settled = phases.settled(record)
    if settled is None or settled.step != DONE:
        return False
    return rules.newest(record) <= quiet
