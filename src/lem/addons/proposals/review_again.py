"""The line of a finding that came back: a pass whose `again` names a finding the owner kept,
whose item went when the work from it landed (the plan of the picks,
`docs/plans/2026-12-13-review-picks-keep-or-drop.md`, task 5 and decision 5).

Its question and its told file say "came back after the work from NAME landed", NAME the kept item's
title that `review/findings.json` holds, since the item's file is gone, and, when a `landed` task
record names that item in its `backlog_item`, that task's slug: the newest by the moment its status
moved, when two do. A kept item is in the backlog folder, untracked, and stays there after the
merge of the task that takes it (decision 6 of
`docs/plans/2026-12-14-backlog-counts-only-its-folder.md`): it goes when the owner deletes it, or
when a branch removes it once git tracks it. A task that landed from it took the work from it; a
dropped task that started from the same item names it too and is never named.
A task of an earlier build that started from a kept item of the reviewer's folder names it there.
With no landed task that names it, the line names the title alone. The task records are read only
when a finding of the line has `again`.
"""

from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING

from lem.addons.proposals import item_files, review_findings
from lem.store import reviewer_items, tasks

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from lem.records.task import Task

# The status of a task whose landing removed the item it started from.
LANDED = "landed"


def landed_of(state: Path) -> dict[str, str]:
    """The slug of the newest landed task of the state folder `state` that names each item of
    the backlog folder or reviewer's item, by the item's file name."""
    checkout = state.parent.parent
    newest: dict[str, Task] = {}
    for record in tasks.every(state):
        name = landed_item(checkout, record.task)
        if name is not None:
            newest[name] = newer(newest.get(name), record.task)
    return {name: landed.slug for name, landed in newest.items()}


def landed_item(checkout: Path, task: Task) -> str | None:
    """The file name of the item of the backlog folder, or of the reviewer's item, that the
    landed task `task` started from, None for a task that did not land or started from
    neither."""
    if task.status != LANDED:
        return None
    given = task.backlog_item or ""
    if item_files.in_folder(given):
        return PurePosixPath(given).name
    path = reviewer_items.relative(checkout, given)
    return None if path is None else Path(path).name


def newer(seen: Task | None, task: Task) -> Task:
    """The task of `seen` and `task` whose status moved last."""
    return task if seen is None or task.since > seen.since else seen


def line_of(
    found: review_findings.Findings, again: str, landed: Mapping[str, str]
) -> str:
    """The line of a finding that came back after the kept finding `again` of `found`, with
    the slug `landed` gives for its item."""
    work = work_of(found.of(again), again, landed)
    return (
        f"It came back after the work from {work} landed; the owner kept it as {again}."
    )


def work_of(
    earlier: review_findings.Finding | None, again: str, landed: Mapping[str, str]
) -> str:
    """The kept item's title in quotes, `again` when the kept finding `earlier` holds none,
    with the slug of the landed task `landed` gives for its item."""
    if earlier is None:
        return f'"{again}"'
    named = earlier.title or again
    title = f'"{named}"'
    kept_path = earlier.item_path
    slug = None if kept_path is None else landed.get(Path(kept_path).name)
    return title if slug is None else f"{title} (the task {slug})"


def came_back_of(
    state: Path,
    chosen: Iterable[review_findings.Finding],
    found: review_findings.Findings | None = None,
) -> dict[str, str]:
    """The line of each finding of `chosen` that came back, by its name; `found` is the
    review's findings of `state` as read already, else they are read here, and neither they
    nor the task records are read when no finding of `chosen` came back."""
    again = {one.name: one.again for one in chosen if one.again is not None}
    if not again:
        return {}
    every = review_findings.read(state) if found is None else found
    landed = landed_of(state)
    return {name: line_of(every, earlier, landed) for name, earlier in again.items()}
