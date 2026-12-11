"""Where a split takes a feature (`lem task split`;
`docs/plans/2026-12-09-lem-proposes-the-split.md`, task 1): before its build. That is while it
is shaping, after the owner's yes to criteria with part headings; while it is building with no
plan on record, the lead's split of a plan that needs more than seven tasks; and at his build of
a plan he read, a plan of the whole asked as "plan only", which the split refuses while that
stop stands.
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.task import build_word, plan_read

if TYPE_CHECKING:
    from lem.records.record import Record

CODE = "split"


def before_build(record: Record) -> bool:
    """Whether the feature is where a split takes it: shaping, building with no plan on
    record, building since the owner's build of its plan, or with its plan held for his
    read once nothing stops it there (`plan_only` cleared)."""
    task = record.task
    if task.status == "shaping":
        return True
    if task.status == "building":
        return task.plan is None or build_word.by_owner(record)
    return plan_read.waits(task) and not task.plan_only


def refusal(record: Record) -> Refusal | None:
    """Why the feature may not be split where it is now, or None."""
    task = record.task
    slug = task.slug
    if before_build(record):
        return None
    if plan_read.waits(task):
        return Refusal(
            CODE,
            f"{slug} stops at its plan for the owner's read, and its parts start at his "
            "build",
            f"his build first: lem task build {slug}, then the split",
        )
    return Refusal(
        CODE,
        f"{slug} is {task.status}, and a split takes a feature that is shaping, building "
        "with no plan on record, or at the owner's build of its plan",
        f"a part of {slug} more is lem task open SLUG --part-of {slug} while {slug} is "
        "queued",
    )
