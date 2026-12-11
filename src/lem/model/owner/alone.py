"""Whether a task goes alone now: one rule, read from the way the task runs (`way.py`: the key
`--auto` or a night opened it, or it went alone by the owner's word on Lem 0.4.26)
(`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, tasks 1, 3 and 5).

A night's task takes the night's path while it runs without him from its open (`night_path`),
which keeps its own approval of the criteria (`model/criteria/approvers.py`, `by_night`). Every
task that runs without him, a night's too, asks him nothing until its pull request (`unasked`):
Lem takes no option for him, and the session decides each question from the project's settings
and notes and logs it. His order in his words that names no task Lem has is his, and outside the
night's path it waits for him in his Inbox (`model/task/read_unasked.py`). The machine's word
"busy" of Lem 0.4.26 (`busy.json`) is read by nothing: a task it sent alone goes on with him
(task 3).
"""

from typing import TYPE_CHECKING, Literal

from lem.kernel.errors import Refusal
from lem.model.owner import way
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.records.task import Task

# What sends a task alone: its way (the key, or his word of Lem 0.4.26), or a night.
type Cause = Literal["word", "night"]


class Alone(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The rule's answer: whether the task goes alone now, by what, and whether it stops after
    its plan."""

    alone: bool
    by: Cause | None = None
    plan_only: bool = False


def night_path(task: Task) -> bool:
    """Whether the task takes the night's path now: the night opened it, and it runs without
    the owner from that open (`way.from_start`); a night's task of Lem 0.4.26 that his "with
    me" or "go alone" reached is off it, and a record of a release before that keeps no moment
    of its word holds no word of his."""
    if task.night is None:
        return False
    return task.mode_since is None or way.from_start(task)


def alone(task: Task) -> Alone:
    """Whether the task goes alone now: it runs without the owner (`way.autonomous`), on the
    night's path or not."""
    if way.autonomous(task):
        cause: Cause = "night" if night_path(task) else "word"
        return Alone(alone=True, by=cause, plan_only=task.plan_only)
    return Alone(alone=False, plan_only=task.plan_only)


def unasked(task: Task) -> Refusal | None:
    """The refusal of a question to the owner in a task that runs without him, a night's too,
    or None: such a task asks him nothing until its pull request, and Lem takes no option for
    him."""
    if not alone(task).alone:
        return None
    slug = task.slug
    return Refusal(
        "autonomous",
        f"{slug} runs without the owner, and Lem asks him nothing until its pull request",
        "decide it from the project's settings and notes, and log it: lem decisions log "
        f'{slug} --by lem --what QUESTION --chose CHOICE --why "WHY"',
    )
