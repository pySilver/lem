"""The lines of the pull request's first lines that place a task among a feature's parts
(`docs/plans/2026-12-09-lem-proposes-the-split.md`, task 2; criteria 3 and 6): for a part, the
feature's branch it merges into, its place among the parts and the other parts with their status
(`model/task/feature_parts.py`, `part_said`); for a task whose plan has more than seven tasks and
no parts, why it stays one pull request, from the decision the lead logs with `--what "the
split"` (`stages/plan.md`), read from the task's decisions and from no key of its own.
"""

from typing import TYPE_CHECKING

from lem.app.tasks import parts
from lem.model.landing.green_words import taken_by
from lem.model.task.feature_parts import part_said
from lem.records.decisions import Taken
from lem.records.record import Record

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.task import Task

# The most tasks one plan holds before the lead splits it (`stages/plan.md`, "one to seven").
SEVEN = 7
# The `--what` of the lead's decision not to split (`stages/plan.md`), compared with case and
# the spaces at either end left out, so that "The split" counts too.
THE_SPLIT = "the split"


def part_line(state: Path, task: Task, branch: str) -> str:
    """The line of a part's pull request, which merges into `branch`; none for a task that is
    no part. A feature whose record does not read is named with no other part."""
    feature = task.part_of
    if feature is None:
        return ""
    found = parts.read_named(state, feature)
    if not isinstance(found, Record):
        return (
            f"**A part of the feature {feature}**, which merges into `{branch}`; its other "
            "parts are not named, since the feature's record does not read."
        )
    records, _ = parts.of(state, found.task)
    return part_said(task, found.task, (one.task for one in records), branch)


def split_decision(task: Task) -> Taken | None:
    """The newest decision of the task on the split, by its `what`."""
    taken = (one for one in reversed(task.decisions) if isinstance(one, Taken))
    return next(
        (one for one in taken if one.what.strip().casefold() == THE_SPLIT), None
    )


def not_split(task: Task, *, has_parts: bool) -> str:
    """Why a task whose plan has more than seven tasks, and which has no parts, stays one pull
    request: the decision on the split, or that none is on record."""
    plan = task.plan
    count = plan.tasks if plan else None
    if has_parts or count is None or count <= SEVEN:
        return ""
    lead = f"**Not split.** The plan has {count} tasks, more than seven"
    decision = split_decision(task)
    if decision is None:
        return (
            f"{lead}, and no decision on the split is on record, so nothing says why it "
            "stays one pull request."
        )
    who = taken_by(decision)
    return (
        f'{lead}; {who} chose "{decision.chose}" (decision {decision.id}): '
        f"{decision.why}"
    )
