"""The sweep of the owner's "busy" on one task that goes alone by it: his answers taken, each
question that waits withdrawn with "No longer asked: you are busy", its pick, and the wake of its
live session (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 1;
`app/tasks/alone_one.py`)."""

from typing import TYPE_CHECKING

from lem.app.tasks import alone_one
from lem.kernel.errors import Refusal
from lem.model.owner import alone
from lem.model.task import alone_word

if TYPE_CHECKING:
    from lem.app.tasks.alone_reach import Reach
    from lem.records.busy import Busy
    from lem.records.record import Record


def one_swept(reach: Reach, record: Record, now: Busy) -> alone_one.Went | str | None:
    """The sweep of one task: what the word did, why it could not, or None for a task that
    does not go alone by "busy". A request somebody else wrote keeps its criteria's ask."""
    rule = alone.alone(record.task, now)
    if rule.by != "busy":
        return None
    slug = record.task.slug
    word = alone_word.Word(
        said=alone_word.BUSY, at=now.at, criteria_his=rule.criteria_his
    )
    try:
        return alone_one.gone(reach, slug, word)
    except Refusal as refusal:
        return f"{slug}: {refusal.why}"
