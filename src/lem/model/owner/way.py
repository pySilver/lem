"""The way a task runs: with the owner, or without him from its open. Two facts read from the
task's record (`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 1).

The key `--auto` or a night's open writes `Task.autonomous` with `mode` `alone` beside it, and
nothing changes either after that. So `autonomous` holds for such a task and for a task of Lem
0.4.26 that went alone by his word, whose record holds `mode` `alone` with no `autonomous`: in
this code only the two opens write that mode. `from_start` holds only for a task that ran
without him from its open: one the key or a night opened here, or a night's task of 0.4.26 whose
word is still the night's (`nights_word`). A task of 0.4.26 that went alone in its middle runs
without him and did not from its start, and a part made from such a feature after the update
copies its mode and its moment, so it is the same.
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lem.records.task import Task


def autonomous(task: Task) -> bool:
    """Whether the task runs without the owner now: the key `--auto` or a night opened it, or it
    went alone by his word on Lem 0.4.26 (`mode` `alone`, which no other write makes now)."""
    return task.autonomous or task.mode == "alone"


def from_start(task: Task) -> bool:
    """Whether the task ran without the owner from its open: the key `--auto` or a night opened
    it, or it is a night's task of Lem 0.4.26 whose word is still the night's."""
    return task.autonomous or nights_word(task)


def nights_word(task: Task) -> bool:
    """Whether the task's word is the one the night's open wrote (`app/tasks/opening.py`):
    "alone", from the moment the task opened."""
    return (
        task.night is not None
        and task.mode == "alone"
        and task.mode_since == task.opened
    )
