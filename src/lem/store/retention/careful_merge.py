"""A careful change that the merge agent merged, and the owner's Seen of it: from the merge to
his Seen it is a row of what waits for him, "Read what merged" (`model/owner/merged.py`), and
retention keeps the task young while the row waits (`rules.py`), so that the review the row
shows is still there when he reads it.

A merge of the owner's, a change that is not careful, and a task that did not land have no
such row.
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lem.records.record import Record


def merged_careful(record: Record) -> bool:
    """Whether the task landed by the merge agent's merge of a careful change."""
    landing = record.landing
    if record.task.status != "landed" or landing is None:
        return False
    merged, proposed = landing.merged, landing.proposed
    by_agent = merged is not None and merged.by == "merger"
    return by_agent and proposed is not None and proposed.careful


def unseen(record: Record) -> bool:
    """Whether the task's careful merge by the merge agent waits for the owner's Seen."""
    landing = record.landing
    return merged_careful(record) and landing is not None and landing.seen is None
