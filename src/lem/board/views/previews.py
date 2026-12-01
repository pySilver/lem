"""Read what a page reads of a task's folder: every file of the task the page opens, with its
size and time, and the plan in its worktree; of any other task, only the files a row of the page
reads by name (the fast track's criterion on Waits for you). Then the bodies the page shows; the
other files stay metadata.

So the walks of task folders that a page makes grow with the files of the task it opens, and its
other reads of task folders with the rows that wait, never with every task that ever ended: a
panel's request listed every task's folder, 82 of its 113 ms on the owner's board of 50 tasks
(measured 2026-12-01). Each draw still reads every task's session acts and looks for its
worktree (`gather.py`)."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.board.views import folder
from lem.board.views.artifacts import listing, pictures, spots
from lem.board.views.artifacts.tab import first_of
from lem.board.views.criteria.asking import fast
from lem.board.views.panel import merged, review, stopped
from lem.model.criteria import waits

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.inputs.layout import Viewer
    from lem.board.views.artifacts.mapped import Entry
    from lem.board.views.world import Seen


def read(seen: Seen, viewer: Viewer, where: Path, worktree: Path) -> Seen:
    """The task of `seen` with the files of its folder `where` that this page reads, and only
    this page's previews, a selected plan from its worktree too."""
    seen = listed(seen, viewer, where, worktree)
    names = names_of(seen, viewer)
    plan = seen.plan_file
    if (
        plan is not None
        and viewer.task == seen.record.task.slug
        and viewer.tab == "artifacts"
    ):
        entry = picked(seen, viewer.path)
        if entry is not None and entry.first:
            plan = replace(plan, text=folder.text_of(worktree, plan.stat.path))
    return replace(seen, prose=folder.prose_of(where, names), plan_file=plan)


def listed(seen: Seen, viewer: Viewer, where: Path, worktree: Path) -> Seen:
    """The task of `seen` with its folder's files as this page reads them."""
    task = seen.record.task
    if task.slug != viewer.task:
        stats = folder.named(where, wanted(seen, viewer))
        return replace(seen, files=tuple(stat.path for stat in stats), stats=stats)
    stats = folder.listed(where)
    return replace(
        seen,
        files=tuple(stat.path for stat in stats),
        stats=stats,
        plan_file=folder.plan_of(worktree, task.plan),
    )


def wanted(seen: Seen, viewer: Viewer) -> frozenset[str]:
    """The files of the folder of the task of `seen` that the page reads by name when it does
    not open the task: the fast track's criterion on its row of Waits for you."""
    task = seen.record.task
    inline = viewer.view == "waits" and viewer.may_act and fast(task)
    if inline and waits.hold_of(task) is not None:
        return frozenset((spots.CRITERIA_DOC,))
    return frozenset()


def names_of(seen: Seen, viewer: Viewer) -> tuple[str, ...]:
    """The task folder's files this page uses, in their folder's order."""
    task = seen.record.task
    names = set(wanted(seen, viewer))
    panel = viewer.task == task.slug
    if panel and viewer.tab == "criteria" and waits.hold_of(task) is not None:
        names.add(spots.CRITERIA_DOC)
    if panel and viewer.tab == "overview":
        names.update(overview(seen))
    if panel and viewer.tab == "artifacts":
        names.update(artifacts(seen, viewer.path))
    return tuple(name for name in seen.files if name in names)


def overview(seen: Seen) -> tuple[str, ...]:
    """The task outcome, its open merge review or the review its careful merge followed, and
    its breaker's document."""
    task = seen.record.task
    breaker = stopped.stopped(task)
    names = ["task.md"]
    if task.status == "open":
        names.append(review.NAME)
    read = merged.followed(seen)
    if read is not None and read.review is not None:
        names.append(read.review)
    if breaker is not None:
        names.append(breaker.document or "breaker.md")
    return tuple(names)


def picked(seen: Seen, path: str | None) -> Entry | None:
    """The preview the Artifacts tab selects from the file list."""
    entries = listing.entries_of(seen)
    chosen = next((one for one in entries if one.path == path), None)
    return chosen or first_of(listing.map_of(seen), entries)


def artifacts(seen: Seen, path: str | None) -> tuple[str, ...]:
    """The selected preview and the documents needed to place media in the map."""
    selected = picked(seen, path)
    names = [selected.path] if selected is not None and not selected.first else []
    if any(name.startswith(spots.MEDIA_FOLDER) for name in seen.files):
        names.extend(
            entry.path for entry in listing.entries_of(seen) if pictures.read(entry)
        )
    return tuple(names)
