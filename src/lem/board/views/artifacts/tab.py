"""The tab Artifacts of a task (`board_task.artifacts_tab` on `main`), in its three views
(`reads.py`, `view_of`): with no file named, the task's page (`page.py`), drawn in the place of the
map; at the address of the list of all the task's files (`addresses.list_href`), its map at the
left and no file shown; at the address of a file, the map and that file at the right. An HTML
page takes the whole width.
"""

from typing import TYPE_CHECKING

from lem.board.inputs.task.artifacts import Artifacts, Shown
from lem.board.views.artifacts import kinds, meta, reads
from lem.board.views.artifacts.addresses import list_href, raw_href, tab_href
from lem.board.views.artifacts.body import body
from lem.board.views.artifacts.chosen import chosen_of
from lem.board.views.artifacts.listing import entries_of, map_of
from lem.board.views.artifacts.page import page_of
from lem.board.views.artifacts.rows import folder_of, section_of

if TYPE_CHECKING:
    from lem.board.views.artifacts.mapped import Entry, Map
    from lem.board.views.world import Seen, World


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
    """The tab Artifacts of the task `seen`: its page, or its map with the file the address
    names."""
    slug = seen.record.task.slug
    if reads.view_of(world.viewer) == "page":
        return Artifacts(
            page=page_of(world, seen),
            files=list_href(world, slug),
            paged=tab_href(world, slug),
        )
    chosen = chosen_of(world, seen)
    named = (one for one in entries_of(seen) if one.path == chosen)
    entry = next(named, None)
    return tabbed(world, seen, map_of(seen), entry, chosen=chosen is not None)


def tabbed(
    world: World, seen: Seen, found: Map, entry: Entry | None, *, chosen: bool
) -> Artifacts:
    """The map with the file `entry` shown, or the words in its place."""
    slug = seen.record.task.slug
    path = entry.path if entry else None
    shown = shown_of(world, seen, entry) if entry else None
    return Artifacts(
        sections=tuple(section_of(world, seen, one, path) for one in found.sections),
        work=tuple(folder_of(world, slug, pile, path) for pile in found.work),
        work_count=found.work_count,
        said=meta.said_of(world, seen, found),
        shown=shown,
        empty=None if shown else empty_of(seen),
        chosen=chosen,
        wide=bool(chosen and shown and shown.alone),
        files=list_href(world, slug),
        paged=tab_href(world, slug),
    )


def empty_of(seen: Seen) -> str:
    """The words where no file is shown."""
    return "Pick a file at the left." if seen.files else "Nothing to show."
