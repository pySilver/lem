"""`lem task split NAME --file CRITERIA`: a feature in parts, from the criteria the owner
approved (`docs/plans/2026-11-27-a-feature-in-parts.md`, step 36b).

The file must be the feature's newest approval word for word, read by the personas or with the
read skipped (`model/task/part_criteria.py`); its headings give the parts and what each part
waits for (`model/task/parts.py`), also over an approval with none, the lead's split of a flat
approval (`docs/plans/2026-12-09-lem-proposes-the-split.md`). A feature is split before its
build, or at the owner's build of a plan of the whole (`model/task/split_when.py`). A task whose
owner's newest word on the split kept it one pull request is refused first, before its file is
read (`model/task/split_records.py`, `kept_whole`). Once no other task holds a part's slug,
`feature/NAME` is cut from origin's base in the feature's worktree, with that plan on it, and
pushed (`split_branch.py`). Under the workspace's claim lock, the checks of the file and the
parts run again on the records as they are then (the check of the owner's word does not run
again), and the feature is written `queued` after every part first, with the headings on its
own criteria, then each part's record: a run cut off between them leaves the feature waiting
for a task with no record, which holds it `queued` (`model/task/behind.py`), and the split run
again makes only the parts that are missing. Last, the owner's directions, the scout's report
and the investigation of the feature go into each part's folder that lacks them
(`split_files.py`), also on a run again, and the split's file stays in the feature's folder as
its `criteria.md`. The parts that are `shaping` start now, each in a session of its own; the
others wait for the parts their headings' marks name, `(after SLUG)`, or for the part before
them when a heading has no mark (`model/task/parts.py`).
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.criteria import texts
from lem.app.tasks import release, split_branch, split_files, split_shown
from lem.kernel import clock, locks
from lem.model.task import part_carry, part_criteria, part_record, parts, split_records
from lem.records.base import Frozen
from lem.store import places, tasks, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.criteria.read import Sheet
    from lem.records.base import Moment
    from lem.records.record import Record

THE_CRITERIA = "the feature's criteria the owner approved"


class Split(Frozen, frozen=True, kw_only=True):
    """The split: the feature, its branch and worktree, the parts in order, the parts that
    start now (each needs its session), and the line to say when origin did not answer."""

    feature: str
    branch: str
    worktree: str
    parts: tuple[split_shown.Made, ...]
    starts: tuple[str, ...]
    said: str | None = None


def feature_written(
    where: places.Workspace, record: Record, found: tuple[parts.Part, ...], now: Moment
) -> Record:
    """The feature queued after the parts `found`, with their headings on its criteria,
    unless a split before queued it so."""
    if split_records.done(record.task, tuple(part.slug for part in found)):
        return record
    change = partial(split_records.queued, found=found, now=now)
    return tasks.update(where.state, record.task.slug, change, record.revision)


def parts_written(
    where: places.Workspace,
    feature: Record,
    sheet: Sheet,
    left: tuple[parts.Part, ...],
    now: Moment,
) -> None:
    """The record of each part in `left`, with its criteria copied from the feature's."""
    approval = part_criteria.approval_of(feature, sheet)
    for part in left:
        criteria = part_carry.carried(feature.task, approval, part.criteria)
        made = part_record.part_record(feature.task, part, criteria, now)
        workspace.published(where.state, made)


def written(
    where: places.Workspace, slug: str, sheet: Sheet
) -> tuple[tuple[parts.Part, ...], frozenset[str]]:
    """Under the claim lock, the checks on the records as they are then, the feature queued
    after its parts, then each part that has no record yet; the parts, and the slugs this
    call made."""
    with locks.held(places.locks_folder(where.state) / workspace.LOCK):
        record = tasks.read(where.state, slug)
        found = split_records.planned(record, sheet, tasks.every(where.state))
        left = split_records.missing(tasks.every(where.state), found, record.task)
        now = clock.now()
        record = feature_written(where, record, found, now)
        parts_written(where, record, sheet, left, now)
        split_files.copied(where, slug, found)
    return found, frozenset(part.slug for part in left)


def checked(where: places.Workspace, record: Record, sheet: Sheet) -> None:
    """Refuse the split before any branch or record, on the records as they are now."""
    every = tasks.every(where.state)
    found = split_records.planned(record, sheet, every)
    split_records.missing(every, found, record.task)


def split(folder: Path, slug: str, path: Path) -> Split:
    """Split the feature `slug` into the parts of the criteria in `path`; refused first, before
    the file is read, when the owner's newest word on the split kept it one pull request."""
    where = places.workspace(folder)
    record = release.checked(where.state, slug)
    split_records.kept_whole(record.task)
    sheet = texts.sheet_at(path, THE_CRITERIA)
    checked(where, record, sheet)
    branch = split_branch.branched(where, slug)
    made = split_shown.shown(where, *written(where, slug, sheet))
    split_files.stays(where, slug, path)
    return Split(
        feature=slug,
        branch=branch.branch,
        worktree=branch.worktree,
        parts=made,
        starts=tuple(part.slug for part in made if part.status == "shaping"),
        said=branch.said,
    )
