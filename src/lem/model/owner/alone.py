"""Whether a task goes alone now: one rule, read from the task's own word and the machine's
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, "How it works", its second chart).

The task's word is "go alone" (with its stop at the plan or not) or "with me", kept in its record
with its moment (`Task.mode`, `mode_since`); a night's task is alone from its open. The machine's
word is "busy" or "back" (`busy.json`). "busy" only adds: a task's own "go alone" stands until
his "with me" on it, busy or not; a "with me" gives way to a "busy" said after it; with no word on
the task, "busy" decides. Under "busy", a request somebody else wrote goes alone in all but its
criteria, which wait for his yes until his own "go alone" on that task (criterion 7). A night's
task takes the night's path while its word is the one the night's open wrote, "alone" from the
moment it opened (`night_path`; `docs/plans/2026-12-05-go-alone-review-fixes.md`, criterion 1):
his first word on it ends that path. His "with me" takes it back to him, as on any task, and a
"busy" after that sends it on as a task of the day; his "go alone" sends it alone by his word,
so that its questions take their options.
"""

from typing import TYPE_CHECKING, Literal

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


def nights_word(task: Task) -> bool:
    """Whether the task's word is the one the night's open wrote (`app/tasks/opening.py`):
    "alone", from the moment the task opened."""
    return (
        task.night is not None
        and task.mode == "alone"
        and task.mode_since == task.opened
    )


def night_path(task: Task) -> bool:
    """Whether the task takes the night's path now: the night opened it, and no word of the
    owner's on it came since, "with me" or "go alone"; a record of a release before that keeps
    no moment of its word holds no word of his."""
    if task.night is None:
        return False
    return task.mode_since is None or nights_word(task)


def busy_holds(task: Task, busy: Busy | None) -> bool:
    """Whether the machine's "busy" reaches the task: he is busy, and the task has no "with
    me" of his said after it."""
    if busy is None or busy.word != "busy":
        return False
    return task.mode_since is None or busy.at > task.mode_since


def alone(task: Task, busy: Busy | None) -> Alone:
    """Whether the task goes alone now, by its word, a night, or his "busy"."""
    if task.mode == "alone":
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
