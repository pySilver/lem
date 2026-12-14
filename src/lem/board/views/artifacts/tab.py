"""The tab Artifacts of a task (`board_task.artifacts_tab` on `main`): at the left the map of the
files a person reads (`front.py`), each with the records and the pictures that hang on it, or
the line `Nothing to read yet`, and under it every other file in the fold "All files" with their
count, in the sections of every task and its working files, a section with no file left out; at
the right the file the address names, else the first of the merge review, the report and the
request (`front.opening`), which a phone does not show until a file is picked.

The fold is open at the address `?files=all` (`addresses.list_href`) and when the file named is
in it, which is marked there; the link "The files" over a file shown goes back to the map, with
the fold open when the file is in it. An HTML page named takes the whole width.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.board.inputs.task.artifacts import Artifacts, Shown
from lem.board.views.artifacts import front, kinds, meta
from lem.board.views.artifacts.addresses import list_href, raw_href, tab_href
from lem.board.views.artifacts.arrange import laid_out
from lem.board.views.artifacts.body import body
from lem.board.views.artifacts.chosen import chosen_of
from lem.board.views.artifacts.listing import entries_of
from lem.board.views.artifacts.pictures import shows_of
from lem.board.views.artifacts.rows import doc_of, folder_of, section_of

if TYPE_CHECKING:
    from lem.board.inputs.task.artifacts import Section
    from lem.board.views.artifacts.mapped import Entry, Map
    from lem.board.views.world import Seen, World

type Entries = tuple[Entry, ...]
type Sections = tuple[Section, ...]

NOTHING = "Nothing to read yet"
DOC = "doc"


def shown_of(world: World, seen: Seen, entry: Entry) -> Shown:
    """The file shown, with its line and its body; an HTML page with the way to open it
    alone."""
    wide = entry.kind == kinds.HTML and not entry.first
    alone = raw_href(world, seen.record.task.slug, entry.path) if wide else None
    return Shown(
        path=entry.path,
        title=entry.spot.title or entry.path,
        kind=entry.kind,
        icon=kinds.ICONS[entry.kind],
        meta=meta.meta_of(world, seen, entry),
        alone=alone,
        body=body(world, seen, entry),
    )


def artifacts(world: World, seen: Seen) -> Artifacts:
    """The tab Artifacts of the task `seen`: its map, its fold, and the file the address
    names or the one the tab opens on."""
    entries = entries_of(seen)
    chosen = chosen_of(world, seen)
    named = next((one for one in entries if one.path == chosen), None)
    return tabbed(world, seen, entries, named)


def tabbed(
    world: World, seen: Seen, entries: Entries, named: Entry | None
) -> Artifacts:
    """The map and the fold of `entries`, with the file `named` shown and marked, else the
    one the tab opens on, or the words in its place."""
    mapped = front.front_of(seen, entries)
    entry = named or front.opening(mapped)
    shown = shown_of(world, seen, entry) if entry else None
    return replace(
        fold_of(world, seen, mapped, entries, named),
        shown=shown,
        empty=None if shown else empty_of(seen),
        chosen=named is not None,
        wide=bool(named and shown and shown.alone),
    )


def fold_of(
    world: World, seen: Seen, mapped: Entries, entries: Entries, named: Entry | None
) -> Artifacts:
    """The map `mapped` of the task's files `entries`, each of its rows with the records and
    the pictures that hang on it, and the fold "All files" of the other files, open at the
    address of the fold or when the file `named` is in it, and marked where it is; the link
    "The files" goes back to the map, the fold open when the file is in it."""
    slug = seen.record.task.slug
    path = named.path if named else None
    laid = laid_out(mapped, entries, shows_of(seen, entries))
    folded = named in laid.rest
    return Artifacts(
        front=tuple(
            doc_of(world, slug, one.doc, path, one.attached) for one in laid.front
        ),
        nothing=None if mapped else NOTHING,
        count=len(laid.rest),
        open=folded or world.viewer.all_files,
        sections=sections_of(world, seen, laid.fold, path),
        work=tuple(folder_of(world, slug, pile, path) for pile in laid.fold.work),
        work_count=laid.fold.work_count,
        said=meta.said_of(world, seen, documents_of(laid.fold, mapped)),
        files=list_href(world, slug) if folded else tab_href(world, slug),
    )


def sections_of(world: World, seen: Seen, found: Map, path: str | None) -> Sections:
    """The sections of the fold that hold a file, with the file `path` marked."""
    held = (one for one in found.sections if one.docs)
    return tuple(section_of(world, seen, one, path) for one in held)


def documents_of(found: Map, mapped: Entries) -> int:
    """The documents of the task: those of the fold and those of the map."""
    docs = [one for one in mapped if one.spot.role == DOC]
    return found.count + len(docs)


def empty_of(seen: Seen) -> str:
    """The words where no file is shown."""
    return "Pick a file at the left." if seen.files else "Nothing to show."
