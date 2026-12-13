"""Read what a page reads of a task's folder: the names of every file of the task the page opens
(`folder_names.py`) and the plan in its worktree; of any other task, none. Then, of those files,
the bodies the page shows, the title of each explainer page the Overview and the Artifacts page
list, the record beside each merge page the Overview lists (`explainer/TIP/explainer.json`, the
time the page was made and its round), and the size and time of each file the page shows them of
(`wanted_of`); the other files stay names. What each view of the tab Artifacts reads,
`artifacts/reads.py` says.

The open task's stamp (`pages/stamps.py`) is `watched`: the stamps of the folders the names come
from and of each file `wanted_of` names, by the same functions the read takes, so that a file the
panel shows moves the stamp, and a file it does not show moves nothing. A view reads the task's
files only through what this module puts in its `Seen`.

So the walks of task folders that a page makes grow with the files of the task it opens, never
with every task that ever ended: a panel's request listed every task's folder, 82 of its 113 ms
on the owner's board of 50 tasks (measured 2026-12-01). Each draw still reads every task's
session acts and looks for its worktree (`gather.py`)."""

from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.board.views import explainer_titles, folder, folder_names
from lem.board.views.artifacts import kinds, listing, pictures, reads, spots
from lem.board.views.panel import explainers, merged, review, stopped
from lem.board.views.world import Seen
from lem.kernel.stamps import stamped
from lem.model.criteria import waits
from lem.records.landing.explainer import Page

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.inputs.layout import Viewer
    from lem.board.views.artifacts.mapped import Entry
    from lem.board.views.facts import Stat
    from lem.kernel.stamps import Stamp
    from lem.records.record import Record

# The task's files on the map of the tab Artifacts.
type Entries = tuple[Entry, ...]
# Paths in the task's folder.
type Names = tuple[str, ...]
# The record of each merge page by its path (`Seen.made`).
type Made = tuple[tuple[str, Page], ...]
# The entry that makes a folder a git worktree, whose plan the page reads.
CHECKOUT = ".git"
# The bytes of a merge page's record read: the records of Lem's own tasks hold 133 at most (`wc -c`
# of `.lem/state/tasks/*/explainer/*/explainer.json`, 2026-12-13); the rest is a guess with room.
# A record past it does not read, and its page shows its file's time.
RECORD_BYTES = 65_536


class Wanted(msgspec.Struct, frozen=True, kw_only=True):
    """What a page reads of the files of the task it opens, by their paths in its folder: the
    bodies it shows (`texts`), the explainer pages whose title and facts it shows (`pages`),
    the records beside the merge pages whose made time and round it shows (`made`), the file
    whose size and time it shows (`stated`), and whether it shows the text of the plan in the
    task's worktree (`plan`)."""

    texts: tuple[str, ...] = ()
    pages: tuple[str, ...] = ()
    made: tuple[str, ...] = ()
    stated: tuple[str, ...] = ()
    plan: bool = False

    @property
    def read(self) -> tuple[str, ...]:
        """Every file whose body, first bytes or facts the page reads."""
        return (*self.texts, *self.pages, *self.made, *self.stated)


def read(seen: Seen, viewer: Viewer, where: Path, worktree: Path) -> Seen:
    """The task of `seen` with the files of its folder `where` that this page reads, and only
    this page's previews, a selected plan from its worktree too; a task the page does not open
    as it is."""
    if seen.record.task.slug != viewer.task:
        return seen
    seen = listed(seen, where, worktree)
    wanted = wanted_of(seen, viewer)
    plan = seen.plan_file
    if plan is not None and wanted.plan:
        plan = replace(plan, text=folder.text_of(worktree, plan.stat.path))
    return replace(
        seen,
        stats=stats_of(where, wanted),
        prose=folder.prose_of(where, wanted.texts),
        plan_file=plan,
        titles=explainer_titles.titles_at(where, wanted.pages),
        made=made_at(where, wanted.made),
    )


def watched(
    record: Record, viewer: Viewer, where: Path, worktree: Path
) -> tuple[Stamp | None, ...]:
    """The stamps of what a page that opens the task of `record` reads of its folder `where`
    and of its worktree: each folder its files' names come from, each file whose body, first
    bytes or facts it reads (`wanted_of`, as `read` takes it), the worktree's `.git` and the
    plan the record names. None stands for a path that is not there."""
    walked = folder_names.TREES.walked(where)
    plan = record.task.plan
    seen = Seen(
        record=record,
        files=walked.files,
        plan_file=folder.plan_of(worktree, plan),
    )
    paths = [
        worktree / CHECKOUT,
        *(where / name for name in wanted_of(seen, viewer).read),
    ]
    if plan is not None:
        paths.append(worktree / plan.path)
    return (*walked.stamps, *map(stamped, paths))


def listed(seen: Seen, where: Path, worktree: Path) -> Seen:
    """The task of `seen` that the page opens, with the names of its folder's files."""
    task = seen.record.task
    return replace(
        seen,
        files=folder_names.TREES.walked(where).files,
        plan_file=folder.plan_of(worktree, task.plan),
    )


def wanted_of(seen: Seen, viewer: Viewer) -> Wanted:
    """What the page of `viewer` reads of the files of the task `seen` (its record, the names
    of its folder's files and its plan): the bodies it shows, the explainer pages it lists,
    and the file the tab Artifacts shows with its size and time, or the plan's text. The map
    of the task's files is placed once, and only for a view of the tab Artifacts that needs
    it (`mapped`)."""
    entries = mapped(seen, viewer)
    entry = picked(entries, viewer.path)
    shown = entry.path if entry is not None and not entry.first else None
    pages = explainer_titles.pages_of(seen, viewer)
    return Wanted(
        texts=shown_texts(names_of(seen, viewer, entries)),
        pages=pages,
        made=records_of(seen, viewer, pages),
        stated=(shown,) if shown else (),
        plan=entry is not None and entry.first,
    )


def records_of(seen: Seen, viewer: Viewer, pages: Names) -> Names:
    """The record beside each merge page of `pages` that is in the task's folder, for the
    Overview, which shows when each page was made; none for any other page."""
    if viewer.tab != "overview":
        return ()
    found = {explainers.record_of(page) for page in pages}
    return tuple(path for path in seen.files if path in found)


def made_at(where: Path, paths: Names) -> Made:
    """The record of each merge page at `paths` in the folder `where`, by its path; a record
    that does not read, or does not decode, is left out, as no record."""
    found: list[tuple[str, Page]] = []
    for path in paths:
        body = folder.head_of(where, path, RECORD_BYTES) or b""
        try:
            page = msgspec.json.decode(body, type=Page)
        except msgspec.DecodeError:
            continue
        found.append((path, page))
    return tuple(found)


def mapped(seen: Seen, viewer: Viewer) -> Entries:
    """The task's files on the map (`listing.entries_of`) when the page of `viewer` reads
    them: a view of the tab Artifacts that names a file, or that places the pictures of
    `media/`; none for any other page."""
    if viewer.path is None and not placed(seen, viewer):
        return ()
    return listing.entries_of(seen) if reads.reads_of(viewer) else ()


def placed(seen: Seen, viewer: Viewer) -> bool:
    """Whether the page of `viewer` places the pictures of the task's `media/` on its map,
    which reads the documents that name them (`reads.py`)."""
    shown = reads.reads_of(viewer)
    if shown is None or not shown.pictures:
        return False
    return any(name.startswith(spots.MEDIA_FOLDER) for name in seen.files)


def stats_of(where: Path, wanted: Wanted) -> tuple[Stat, ...]:
    """The size and time of each file of the folder `where` that the page shows them of: the
    explainer pages it lists and the file it shows, in order."""
    names = sorted({*wanted.pages, *wanted.stated})
    found = (folder.stat_of(where / name, name) for name in names)
    return tuple(stat for stat in found if stat is not None)


def shown_texts(names: tuple[str, ...]) -> tuple[str, ...]:
    """The files of `names` whose text the board shows: no hidden file, no lock, and no
    picture or other file it shows by link or image only (`folder.prose_of`)."""
    return tuple(
        name
        for name in names
        if listing.listed(name) and kinds.kind_of(name) not in folder.UNSHOWN
    )


def names_of(seen: Seen, viewer: Viewer, entries: Entries) -> tuple[str, ...]:
    """The task folder's files this page uses, in their folder's order; `entries` is the map
    of the task's files when the page reads it (`mapped`)."""
    task = seen.record.task
    names: set[str] = set()
    if viewer.tab == "criteria" and waits.hold_of(task) is not None:
        names.add(spots.CRITERIA_DOC)
    if viewer.tab == "overview":
        names.update(overview(seen))
    if viewer.tab == "artifacts":
        names.update(artifacts(seen, viewer, entries))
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


def picked(entries: Entries, path: str | None) -> Entry | None:
    """The file the address of the Artifacts tab names, when it is one of the task's entries
    on the map: the tab with no file named shows the task's page or the list, and no file."""
    if path is None:
        return None
    return next((one for one in entries if one.path == path), None)


def artifacts(seen: Seen, viewer: Viewer, entries: Entries) -> tuple[str, ...]:
    """The file the tab shows, and what its view reads beside it (`reads.py`): the page's
    documents, or the documents needed to place media in the map of the list and of a named
    file, of the map `entries`."""
    selected = picked(entries, viewer.path)
    names = [selected.path] if selected is not None and not selected.first else []
    shown = reads.reads_of(viewer)
    if shown is not None and shown.documents:
        names.extend(reads.documents_of(seen.record.task))
    if placed(seen, viewer):
        names.extend(entry.path for entry in entries if pictures.read(entry))
    return tuple(names)
