"""Read what a page reads of a task's folder: every file of the task the page opens, with its
size and time, and the plan in its worktree; of any other task, none. Then the bodies the page
shows, and the title of each explainer page the Overview and the Artifacts page list; the other
files stay metadata. What each view of the tab Artifacts reads, `artifacts/reads.py` says.

So the walks of task folders that a page makes grow with the files of the task it opens, never
with every task that ever ended: a panel's request listed every task's folder, 82 of its 113 ms
on the owner's board of 50 tasks (measured 2026-12-01). Each draw still reads every task's
session acts and looks for its worktree (`gather.py`)."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.board.views import explainer_titles, folder
from lem.board.views.artifacts import listing, pictures, reads, spots
from lem.board.views.panel import merged, review, stopped
from lem.model.criteria import waits

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.inputs.layout import Viewer
    from lem.board.views.artifacts.mapped import Entry
    from lem.board.views.world import Seen


def read(seen: Seen, viewer: Viewer, where: Path, worktree: Path) -> Seen:
    """The task of `seen` with the files of its folder `where` that this page reads, and only
    this page's previews, a selected plan from its worktree too; a task the page does not open
    as it is."""
    if seen.record.task.slug != viewer.task:
        return seen
    seen = listed(seen, where, worktree)
    names = names_of(seen, viewer)
    plan = seen.plan_file
    if plan is not None and viewer.tab == "artifacts":
        entry = picked(seen, viewer.path)
        if entry is not None and entry.first:
            plan = replace(plan, text=folder.text_of(worktree, plan.stat.path))
    return replace(
        seen,
        prose=folder.prose_of(where, names),
        plan_file=plan,
        titles=explainer_titles.titles_of(seen, viewer, where),
    )


def listed(seen: Seen, where: Path, worktree: Path) -> Seen:
    """The task of `seen` that the page opens, with its folder's files."""
    task = seen.record.task
    stats = folder.listed(where)
    return replace(
        seen,
        files=tuple(stat.path for stat in stats),
        stats=stats,
        plan_file=folder.plan_of(worktree, task.plan),
    )


def names_of(seen: Seen, viewer: Viewer) -> tuple[str, ...]:
    """The task folder's files this page uses, in their folder's order."""
    task = seen.record.task
    names: set[str] = set()
    if viewer.tab == "criteria" and waits.hold_of(task) is not None:
        names.add(spots.CRITERIA_DOC)
    if viewer.tab == "overview":
        names.update(overview(seen))
    if viewer.tab == "artifacts":
        names.update(artifacts(seen, viewer))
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
    """The file the address of the Artifacts tab names, when it is one of the task's: the tab
    with no file named shows the task's page or the list, and no file."""
    if path is None:
        return None
    entries = listing.entries_of(seen)
    return next((one for one in entries if one.path == path), None)


def artifacts(seen: Seen, viewer: Viewer) -> tuple[str, ...]:
    """The file the tab shows, and what its view reads beside it (`reads.py`): the page's
    documents, or the documents needed to place media in the map of the list and of a named
    file."""
    selected = picked(seen, viewer.path)
    names = [selected.path] if selected is not None and not selected.first else []
    shown = reads.reads_of(viewer)
    if shown is not None and shown.documents:
        names.extend(reads.documents_of(seen.record.task))
    placed = shown is not None and shown.pictures
    if placed and any(name.startswith(spots.MEDIA_FOLDER) for name in seen.files):
        names.extend(
            entry.path for entry in listing.entries_of(seen) if pictures.read(entry)
        )
    return tuple(names)
