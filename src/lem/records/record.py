"""`tasks/SLUG/task.json`: one record per task, written whole.

`schema` is the form of the record, `release` the release of Lem the task began on (the store
refuses the write of a newer one), and `revision` counts its writes: a write names the revision it
read, and a stale one is refused (`store.tasks.update`). `went_on` is the release that wrote the
record of a task that goes on after its breaker (`app/tasks/goes_on.py`, `carried_record`), and it
is left out of every other record, which is written as before: it tells such a go-on from one that
Lem 0.4.24 wrote, which had no such key (`store/night_form.py`).
"""

from msgspec import UNSET, UnsetType

from lem.records.base import Frozen
from lem.records.journal.entry import Entry
from lem.records.landing.record import Landing
from lem.records.task import Task

# The default form of task.json, which a record keeps until it holds a key that needs a higher
# one (`store/forms.py`).
SCHEMA = 1


class Record(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """A task's whole record: its form, its release, its revision, the task, its landing, its
    journal, and the release that wrote it when it goes on after a breaker. Every field is
    written, its form too, which a default would leave out; `went_on` only when it is set."""

    schema: int = SCHEMA
    release: str
    revision: int = 0
    task: Task
    landing: Landing | None = None
    journal: tuple[Entry, ...] = ()
    went_on: str | UnsetType = UNSET
