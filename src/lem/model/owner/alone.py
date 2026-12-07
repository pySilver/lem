"""Whether a task goes alone now: one rule, read from the way the task runs (`way.py`: the key
`--auto` or a night opened it, or it went alone by the owner's word on Lem 0.4.26) and from the
machine's word of Lem 0.4.26, which still feeds it until it goes
(`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 1).

The machine's word is "busy" or "back" (`busy.json`), which only adds: with no word on the task,
"busy" decides; under it, a request somebody else wrote goes alone in all but its criteria. A
night's task takes the night's path while it runs without him from its open (`night_path`).
"""

from typing import TYPE_CHECKING, Literal

from lem.model.owner import way
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.records.busy import Busy
    from lem.records.task import Task

# What sends a task alone: his word on it, his "busy" on the machine, or a night.
type Cause = Literal["word", "busy", "night"]


class Alone(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The rule's answer: whether the task goes alone now, by what, whether it stops after its
    plan, and whether its criteria still wait for his yes."""

    alone: bool
    by: Cause | None = None
    plan_only: bool = False
    criteria_his: bool = False


def someone_else(task: Task) -> bool:
    """Whether somebody else wrote the request: as its shape says, or, before it has one,
    when it came from a ticket."""
    if task.shape is not None:
        return task.shape.someone_else
    return task.ticket is not None


def night_path(task: Task) -> bool:
    """Whether the task takes the night's path now: the night opened it, and it runs without
    the owner from that open (`way.from_start`); a night's task of Lem 0.4.26 that his "with
    me" or "go alone" reached is off it, and a record of a release before that keeps no moment
    of its word holds no word of his."""
    if task.night is None:
        return False
    return task.mode_since is None or way.from_start(task)


def busy_holds(task: Task, busy: Busy | None) -> bool:
    """Whether the machine's "busy" reaches the task: he is busy, and the task has no "with
    me" of his said after it."""
    if busy is None or busy.word != "busy":
        return False
    return task.mode_since is None or busy.at > task.mode_since


def alone(task: Task, busy: Busy | None) -> Alone:
    """Whether the task goes alone now: it runs without the owner (`way.autonomous`), on the
    night's path or not, or his "busy" reaches it."""
    if way.autonomous(task):
        cause: Cause = "night" if night_path(task) else "word"
        return Alone(alone=True, by=cause, plan_only=task.plan_only)
    if busy_holds(task, busy):
        return Alone(
            alone=True,
            by="busy",
            plan_only=task.plan_only,
            criteria_his=someone_else(task),
        )
    return Alone(alone=False, plan_only=task.plan_only)


def takes_options(task: Task, busy: Busy | None) -> bool:
    """Whether Lem takes the options of the task for the owner now: it goes alone by his word
    on it or by his "busy"; a night's task keeps its own path."""
    rule = alone(task, busy)
    return rule.alone and rule.by != "night"
