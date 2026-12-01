"""A careful change that the merge agent merged: its panel shows the review of the read the
merge followed (`board/views/panel/merged.py`). A merge of the owner's, a change that is not
careful, and a task that did not land have none.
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
