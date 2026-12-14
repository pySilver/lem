"""The rule of a live step (task 1 of
`docs/plans/2026-12-13-ended-task-goes-whole-after-keep-days.md`): the hourly prune deletes an
ended task whole once it has had no activity for `state.keep_days` days, but keeps its whole
folder while a live step still needs it, and deletes it at the first run after that need ends
(criterion 2).

A live step needs an ended task in six cases, each read with the rule that already holds it:

- it is a part of a feature that has not ended (`Task.part_of`, `model/task/feature_parts.py`);
- a task that has not ended, in any status, names it in its `after`: `model/task/holds.py`
  `moved` keeps `after` past `queued`, and `model/task/behind.py` `waited` reads it for a task in
  shaping, building, planned or ready too, where a gone task reads as "no task";
- a task that has not ended waits for it as the repair of a red base (`model/task/red_base.py`
  `dependency`), also in the hold a park put aside (`Parked.held`), which its resume gives back
  (`holds.resumed`);
- it is a dropped task in the line of a resumed task that has not ended (`Task.resumed_from`,
  `model/task/resumes.py`), since the criteria of a resumed task read every task of its line;
- a dropped task that its resume still opens from its breaker names it in its `after`
  (`resumes.from_breaker`): the resume copies that `after` into the task it opens
  (`resumes.breaker_task`), which `behind.waited` reads; the need ends when that drop goes on,
  or when the prune deletes the drop at its own `state.keep_days`;
- git still lists a worktree of the task, at its path or on its branch: the fact the cleanup
  refuses on (`app/landing/clean.py` `place_facts`), which the caller reads and gives.

The rule reads no git and no file: the caller gives every record of its read and the path of
the worktree git lists, or None.
"""

from typing import TYPE_CHECKING

from lem.model.task import red_base, resumes
from lem.model.task.claim import ENDED
from lem.records.holds import Blocked, Parked

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.records.record import Record
    from lem.records.task import Task

type Records = tuple[Record, ...]
type Origins = dict[str, str | None]


def why(old: Record, every: Records, *, worktree: str | None) -> str | None:
    """Why a live step needs the ended task of `old`, naming the task that needs it or the
    worktree that git lists for it (`worktree`), or None when no live step does. `every` is
    every record of the read, `old` too."""
    task = old.task
    tasks = (record.task for record in every)
    going = tuple(one for one in tasks if one.status not in ENDED)
    found = (
        feature_of(task, going)
        or waiting_for(task, every)
        or repaired_by(task, going)
        or line_of(task, every, going)
    )
    if found is not None:
        return found
    if worktree is not None:
        return f"git lists a worktree of {task.slug} at {worktree}"
    return None


def feature_of(task: Task, going: Iterable[Task]) -> str | None:
    """The reason when `task` is a part of a feature that has not ended."""
    feature = task.part_of
    if feature is None:
        return None
    for one in going:
        if one.slug == feature:
            status = one.status
            return f"{task.slug} is a part of the feature {feature}, which is {status}"
    return None


def waiting_for(task: Task, every: Records) -> str | None:
    """The reason when a task that has not ended names `task` in its `after`, or a dropped
    one that its resume still opens from its breaker (`resumes.from_breaker`)."""
    for record in every:
        one = record.task
        if task.slug not in one.after:
            continue
        if one.status not in ENDED or resumes.from_breaker(one, every):
            return f"{one.slug}, which is {one.status}, waits for {task.slug}"
    return None


def repaired_by(task: Task, going: Iterable[Task]) -> str | None:
    """The reason when a task that has not ended waits for `task` as the repair of a red
    base, in its hold or in the hold a park put aside."""
    for one in going:
        if repair_of(one) == task.slug:
            return f"{one.slug} waits for {task.slug} as the repair of a red base"
    return None


def repair_of(task: Task) -> str | None:
    """The repair a red-base block of `task` waits for, also the block its park put aside."""
    hold = task.hold
    if not isinstance(hold, Parked):
        return red_base.dependency(task)
    held = hold.held
    if not isinstance(held, Blocked):
        return None
    return held.after if held.why == red_base.WHY else None


def line_of(task: Task, every: Records, going: Iterable[Task]) -> str | None:
    """The reason when `task` is in the line of resumes of a task that has not ended: each
    task the one that has not ended went on from, back to the first of its line."""
    origins = {record.task.slug: record.task.resumed_from for record in every}
    for one in going:
        if task.slug in went_on_from(one.slug, origins):
            return f"{one.slug}, which is {one.status}, goes on from {task.slug}"
    return None


def went_on_from(slug: str, origins: Origins) -> tuple[str, ...]:
    """Each task `slug` went on from, nearest first; a line that goes round stops where a task
    is met twice (`resumes.first_of` refuses such a line where a command reads it)."""
    met = [slug]
    origin = origins.get(slug)
    while origin is not None and origin not in met:
        met.append(origin)
        origin = origins.get(origin)
    return tuple(met[1:])
