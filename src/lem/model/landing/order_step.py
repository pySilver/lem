"""The step the order rule gives one subject: a task by its slug, or a run of the checks by its
whole entry in the machine's line, what it may do next and why.

It sits below the rule's parts (`order.py`, `order_runs.py`), which each make steps, so that the
part of the runs need not import the rule that calls it.
"""

from typing import Literal

from lem.model.landing.line_records import Entry
from lem.records.base import Frozen, Slug

# What a subject may do next: a queued task takes its `turn` or waits (`wait`); a task of the
# merge line holds the `front`, waits `behind` its holder, or is tried (`try`); a run of the
# checks starts (`start`), waits `behind` the first in the line, or for a `place`.
type Kind = Literal["turn", "wait", "front", "behind", "try", "start", "place"]


class Step(Frozen, frozen=True, kw_only=True):
    """What one subject may do next, and why: a task by its slug, a run by its whole entry, so
    that two runs of one task in one repository are two steps. A run's step that waits `behind`
    names the first run of its kind (`first`), and one that waits for a `place` how many places
    of its kind are held (`held`)."""

    subject: Slug | Entry
    step: Kind
    why: str
    first: Entry | None = None
    held: int | None = None


type Steps = tuple[Step, ...]
