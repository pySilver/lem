"""`lem task alone SLUG [--plan-only]` and `lem task with-me SLUG`: the owner's word on one task,
or on a feature and each of its parts that did not end
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, criteria 1, 3, 5 and 6, task 1).

"go alone, plan only" on a task whose plan is committed (on record, or in its branch at the path
of `lem task plan-file SLUG`, as a restart of its lead reads it before the record says so) or on
the fast track, which has no plan, works as "go alone", and the line for the owner says so. On a
feature, a refusal of the feature itself refuses the word; a part whose merge went its way is
named in the line and keeps its record.
"""

from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app import task_reads
from lem.app.tasks import alone_one, plans, release
from lem.kernel.errors import Refusal
from lem.model.task import alone_word, claim, feature_parts
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.app.tasks.alone_reach import Reach
    from lem.records.record import Record
    from lem.records.task import Task

ALONE = (
    "{slug} goes alone: Lem takes the recommended option of each question for the owner, and "
    "the merge is his."
)
WITH_ME = (
    "{slug} asks the owner again: the options Lem took stay, and the merge stays his."
)
OLDER = (
    "{slug} has a newer word of the owner's on record, and this one changes nothing."
)
PLAN_TAKEN = (
    " Its plan is committed, or it is on the fast track, so go alone, plan only works as go "
    "alone."
)
PAST_MERGE = " The merge of {listed} went its way, and the word changes nothing there."


class Said(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The word on each task it reached, the parts whose merge went its way, and whether a
    "plan only" works as "go alone"."""

    word: str
    tasks: tuple[alone_one.Went, ...]
    past_merge: tuple[str, ...] = ()
    plan_taken: bool = False


def on_branch(reach: Reach, task: Task) -> bool:
    """Whether the task's branch holds its plan, at the path `lem task plan-file SLUG` gives."""
    if task.branch is None:
        return False
    named = plans.plan_file(reach.here.where, task.slug, None)
    path = str(PurePosixPath(named.found or named.path))
    git, checkout = reach.here.ports.git, reach.here.where.checkout
    return git.show(checkout, task.branch, path) is not None


def planned(reach: Reach, record: Record) -> bool:
    """Whether the task's plan is committed, or the task is on the fast track, which has none."""
    task = record.task
    small = task.shape is not None and task.shape.track == "small"
    return small or task.plan is not None or on_branch(reach, task)


def reached(reach: Reach, record: Record) -> tuple[str, ...]:
    """The task, and for a feature each of its parts that did not end, in their order."""
    records = task_reads.surveyed(reach.here.where.state).records
    parts = feature_parts.parts_of(record.task, (one.task for one in records))
    going = (one.slug for one in parts if one.status not in claim.ENDED)
    return (record.task.slug, *going)


def part_went(reach: Reach, slug: str, word: alone_word.Word) -> alone_one.Went | str:
    """The word on one part; its name, when its merge went its way."""
    try:
        return alone_one.gone(reach, slug, word)
    except Refusal as refusal:
        if refusal.code in {"merged", "merge-on-its-way"}:
            return slug
        raise


def said(reach: Reach, slug: str, word: alone_word.Word) -> Said:
    """Say the word on the task `slug`, and on each part of it that did not end: a refusal of
    the task itself refuses the word."""
    record = release.checked(reach.here.where.state, slug)
    taken = word.plan_only and planned(reach, record)
    word = replace(word, plan_only=word.plan_only and not taken)
    targets = reached(reach, record)
    went = (
        alone_one.gone(reach, targets[0], word),
        *(part_went(reach, one, word) for one in targets[1:]),
    )
    return Said(
        word=word.said,
        tasks=tuple(one for one in went if not isinstance(one, str)),
        past_merge=tuple(one for one in went if isinstance(one, str)),
        plan_taken=taken,
    )


def line(slug: str, done: Said) -> str:
    """The line for the owner after his word."""
    if not any(one.changed for one in done.tasks):
        return OLDER.format(slug=slug)
    said_line = (WITH_ME if done.word == "with-me" else ALONE).format(slug=slug)
    if done.plan_taken:
        said_line += PLAN_TAKEN
    if done.past_merge:
        said_line += PAST_MERGE.format(listed=", ".join(done.past_merge))
    return said_line
