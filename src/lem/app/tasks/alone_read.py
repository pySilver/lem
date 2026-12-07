"""Whether a task goes alone now, which `lem task show` and `lem task list` give beside the task's
`autonomous` (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 1;
`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 1).

The rule is `model/owner/alone.py`'s, read from the task's record alone. The same rule places the
question of an owner's hold a write puts (`hold_placed`, `model/asks/place.py`).
"""

from typing import TYPE_CHECKING

from lem.model.asks import place
from lem.model.owner import alone, way
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.records.record import Record
    from lem.records.task import Task


class Read(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The rule's answer for one task, and whether it runs without the owner by its way
    (`model/owner/way.py`)."""

    alone: bool
    by: str | None
    autonomous: bool = False


def read_of(task: Task) -> Read:
    """Whether the task goes alone now."""
    rule = alone.alone(task)
    return Read(alone=rule.alone, by=rule.by, autonomous=way.autonomous(task))


def hold_placed(before: Task, record: Record) -> Record:
    """The record with the place of the owner's hold its write put, as the task stands in that
    write (`model/asks/place.py`)."""
    return place.hold_placed(before, record)
