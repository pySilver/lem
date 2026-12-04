"""`lem task read`: what refuses a read before it is written. The tasks its queue and the task's
`after` name (`model/task/read.py`), and, for a read whose wait is the owner's yes to the
criteria, a `criteria.md` that his Inbox would read with a code fence left open
(`model/criteria/inbox_fences.py`): the fast track's criterion for a request someone else wrote and
a lead's doubt reach him through this wait."""

from typing import TYPE_CHECKING

from lem.app.criteria import texts
from lem.app.criteria.where import NAME
from lem.model.task import read as reading
from lem.store import places, task_file

if TYPE_CHECKING:
    from lem.records.record import Record

CRITERIA = "criteria"


def checked(
    where: places.Workspace, record: Record, queue: reading.Queue
) -> reading.Parts:
    """Refuse the read that may not be written, from the tasks its queue and the task's
    `after` name, and from the criteria its wait puts before the owner; give the feature's
    parts among those tasks, which the read keeps."""
    named = task_file.named(where.state, queue.after + record.task.after)
    parts = reading.parts_of(record.task, (one.task for one in named))
    statuses = {one.task.slug: one.task.status for one in named}
    refused = reading.refusal(record, queue, statuses, parts)
    if refused is not None:
        raise refused
    if queue.wait == CRITERIA:
        slug = record.task.slug
        texts.inbox_checked(places.task_folder(where.state, slug) / NAME)
    return parts
