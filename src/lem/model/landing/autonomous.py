"""The mark of a pull request whose task runs without the owner
(`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 2, criteria 3 and 4).

Such a task's pull request carries the GitHub label `autonomous`, which the gh adapter makes on
the repository before the create or the edit that gives it (`gh label create --force`, which
sets its color and description again each time). A task that ran without him from its open (the
key `--auto`, or a night's) has the line `LINE` first in its text, with green or not green
directly below it (`app/landing/pr_head.py`). The label keeps the name `autonomous` while the key
is `--auto`: the key is what he types, the label is what a reader of the pull request sees.
"""

from typing import TYPE_CHECKING

from lem.model.owner import way
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.model.landing.world import PullSeen
    from lem.records.task import Task

LINE = "Autonomous: it ran without the owner from its start; the merge is the owner's."
# The line of the owner's merge mark in the pull request: by his word, or, for a task that ran
# without him from its start, the mark `lem land propose` wrote (`model/task/merge_mark.py`).
REVIEWS = "The owner reviews this one before the merge, by his word."
STARTED = (
    "The owner reviews this one before the merge: it ran without him from its start."
)


class Label(Frozen, frozen=True, kw_only=True):
    """A label of the repository's pull requests: its name, its color as six hex digits with no
    `#`, and its description (GitHub keeps 100 characters of it)."""

    name: str
    color: str
    description: str


LABEL = Label(
    name="autonomous",
    color="5319e7",
    description="Lem ran this task without the owner; the owner reviews it before the merge.",
)


def reviews(task: Task) -> tuple[str, ...]:
    """The line of the owner's merge mark, when the task has one: why he reviews it before the
    merge, a start without him (`way.from_start`) or his word."""
    if task.owner_review is None:
        return ()
    return (STARTED if way.from_start(task) else REVIEWS,)


def labels(task: Task) -> tuple[Label, ...]:
    """The labels the task's pull request carries: `autonomous` while the task runs without the
    owner (`way.autonomous`), a night's too, else none."""
    return (LABEL,) if way.autonomous(task) else ()


def labelled(pull: PullSeen, task: Task) -> bool:
    """Whether the pull request carries each label the task's pull request wants; a label the
    owner removed on GitHub makes it false, so that the next proposal gives it again."""
    return all(label.name in pull.labels for label in labels(task))
