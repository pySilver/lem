"""One line of `settled.jsonl` in the state folder: a decision that a level took without the
owner, for his ruling of 2026-12-01 "The queue now, and a count that decides about the
coordinator". The line stays until the prune deletes its task whole (`store/task_logs.py`).

The question gate's lines are the questions that an earlier answer or a ruling already settled:
their `why` cites it. Lem appends the file, and reads it only to remove the lines of a task the
prune deletes; `tools/decision_count.py` counts it.
"""

from lem.records.base import Moment, Slug, Tagged
from lem.records.decisions import Level


class Settled(Tagged, tag="settled", frozen=True, kw_only=True):
    """A decision taken without the owner: when, the task, the level, what was asked, the
    option chosen and why, each on one line, and for a pick by time of Lem 0.4.19 the minutes
    the card waited."""

    at: Moment
    task: Slug
    by: Level
    what: str
    chose: str
    why: str
    waited: int | None = None
