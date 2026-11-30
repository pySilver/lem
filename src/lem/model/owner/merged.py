"""The row of a careful change that the merge agent merged (the owner's pick A1 of
2026-11-30): "Read what merged", from the merge to his Seen on the board or in a session, with
the why of the read the merge followed. The task is landed, so the row is made beside the rows
of an ended task; a merge of his, or of a change that is not careful, has none
(`store/retention/careful_merge.py`)."""

from typing import TYPE_CHECKING

from lem.model.landing import merged_read
from lem.model.owner.looks import Row
from lem.store.retention import careful_merge

if TYPE_CHECKING:
    from lem.model.owner.looks import Look, Rows
    from lem.records.landing.merge import Merged
    from lem.records.landing.record import Landing

KIND = "merged"


def merged_rows(look: Look) -> Rows:
    """The row of the task's careful merge by the merge agent, while it waits for his Seen."""
    record = look.record
    landing = record.landing
    if careful_merge.unseen(record) and landing is not None and landing.merged:
        return (row_of(record.task.slug, landing, landing.merged),)
    return ()


def row_of(slug: str, landing: Landing, merged: Merged) -> Row:
    """The row of the merge `merged` of the landing of the task `slug`."""
    read = merged_read.followed(landing)
    return Row(
        kind=KIND,
        key=f"{KIND}:{slug}",
        task=slug,
        since=merged.at,
        why=None if read is None else read.why,
        tip=merged.merged_head,
    )
