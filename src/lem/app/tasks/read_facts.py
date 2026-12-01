"""`lem task read`: the shape a read writes, with what it keeps of the read before
(`model/task/read_again.py`), and the read of the dropped task a resumed request goes on from."""

from typing import TYPE_CHECKING

from lem.model.task import read_again
from lem.store import task_file

if TYPE_CHECKING:
    from lem.model.task.read import Queue
    from lem.records.record import Record
    from lem.records.task import Shape
    from lem.store import places


def shape_of(
    where: places.Workspace,
    record: Record,
    given: Shape,
    queue: Queue,
    *,
    owner_wrote: bool,
) -> Shape:
    """The shape the read writes: `given`, with who wrote the request and the fit kept."""
    again = read_again.Again(
        owner_wrote=owner_wrote,
        order=queue.order,
        after=queue.after,
        origin=origin_shape(where, record),
    )
    return read_again.kept(record.task, given, again)


def origin_shape(where: places.Workspace, record: Record) -> Shape | None:
    """The read of the dropped task that `record` goes on from, before its own first read."""
    origin = record.task.resumed_from
    if record.task.shape is not None or origin is None:
        return None
    found = task_file.named(where.state, (origin,))
    return found[0].task.shape if found else None
