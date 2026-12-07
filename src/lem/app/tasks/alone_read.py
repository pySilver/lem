"""Whether a task goes alone now, with each guess its going alone still owes, which `lem task show`
and `lem task list` give (`guesses_due`, beside the task's `autonomous`), and the merge mark of a
task opened while the owner is busy (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`,
task 1).

The rule is `model/owner/alone.py`'s, with the owner's word on the machine read from `busy.json`
of Lem's home folder; the guesses its going alone still owes are `model/asks/guesses.py`'s. The
same word places the question of an owner's hold a write puts (`hold_placed`,
`model/asks/place.py`).
"""

import os
from typing import TYPE_CHECKING

from lem.kernel import paths
from lem.model.asks import guesses, place
from lem.model.owner import alone, way
from lem.model.task import merge_mark
from lem.records.base import Frozen
from lem.store import busy

if TYPE_CHECKING:
    from lem.records.busy import Busy
    from lem.records.record import Record
    from lem.records.task import Task


class Read(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The rule's answer for one task, whether it runs without the owner by its way
    (`model/owner/way.py`), and each guess its going alone still owes."""

    alone: bool
    by: str | None
    criteria_his: bool
    autonomous: bool = False
    guesses_due: tuple[str, ...]


def word() -> Busy | None:
    """The owner's word on this machine, from Lem's home folder of the command's environment."""
    return busy.read(paths.home(os.environ))


def read_of(task: Task, said: Busy | None) -> Read:
    """Whether the task goes alone now, with the owner's word `said` on the machine."""
    rule = alone.alone(task, said)
    return Read(
        alone=rule.alone,
        by=rule.by,
        criteria_his=rule.criteria_his,
        autonomous=way.autonomous(task),
        guesses_due=guesses.due(task),
    )


def opened(record: Record) -> Record:
    """The first record of a task with the owner's merge mark while he is busy; as it is
    otherwise."""
    said = word()
    if said is None or said.word != "busy":
        return record
    return merge_mark.marked(record, merge_mark.busy_why(said.at), record.task.opened)


def takes_options(task: Task, said: Busy | None) -> bool:
    """Whether Lem takes the task's options for the owner now, with his word `said` on the
    machine: it goes alone by his word on it or his "busy" (`alone.takes_options`)."""
    return alone.takes_options(task, said)


def hold_placed(before: Task, record: Record) -> Record:
    """The record with the place of the owner's hold its write put, as the task stands in that
    write and with the owner's word on the machine read now (`model/asks/place.py`)."""
    return place.hold_placed(before, record, word())
