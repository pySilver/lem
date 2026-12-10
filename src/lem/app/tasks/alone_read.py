"""Whether a task runs without the owner, which `lem task show` and `lem task list` give as its
`autonomous` (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 1;
`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 1).

The rule is `model/owner/way.py`'s, read from the task's record alone. The place of the question
of an owner's hold a write puts is `model/asks/place.py`'s (`hold_placed`).
"""

from typing import TYPE_CHECKING

from lem.model.asks import place
from lem.model.owner import way
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.records.record import Record
    from lem.records.task import Task


class Read(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """Whether one task runs without the owner by its way (`model/owner/way.py`)."""

    autonomous: bool


def read_of(task: Task) -> Read:
    """Whether the task runs without the owner by its way."""
    return Read(autonomous=way.autonomous(task))


def hold_placed(before: Task, record: Record) -> Record:
    """The record with the place of the owner's hold its write put, as the task stands in that
    write (`model/asks/place.py`)."""
    return place.hold_placed(before, record)
