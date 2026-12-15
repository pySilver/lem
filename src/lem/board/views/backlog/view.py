"""The view Backlog, `/HOST/WORKSPACE/backlog` (`board_pages.backlog_page` on `main`): the
backlog's items by the worth each gives itself, each group open or folded as the owner left it on
his device; the line of what it holds, the filter of the address and its chips."""

from typing import TYPE_CHECKING

from lem.board.inputs.backlog import Backlog, Shelf
from lem.board.inputs.layout import KeyGroup, Keys
from lem.board.views.backlog import filters, folds, groups
from lem.board.views.backlog.entry import entry_of
from lem.board.views.backlog.summary import summary_of

if TYPE_CHECKING:
    from lem.board.views.backlog.wanted import Wanted
    from lem.board.views.backlog_read import Shelved
    from lem.board.views.world import World
    from lem.records.record import Record

KEYS = Keys(
    id="backlog-keys",
    groups=(
        KeyGroup(keys=("/",), word="filter"),
        KeyGroup(keys=("J", "K"), word="move"),
        KeyGroup(keys=("Enter",), word="open or close"),
        KeyGroup(keys=("R",), word="read again"),
    ),
)
NOT_READ = "The backlog was not read: {why}."
NONE = "No item in {folder}. The polish pass of a landing files items, and /backlog adds one."


def backlog(world: World, want: Wanted) -> Backlog:
    """The Backlog view of the world, with the filter `want` of its address."""
    base = world.viewer.base
    shelved = world.backlog
    records = tuple(seen.record for seen in world.tasks)
    found = shelved.entries if shelved else ()
    return Backlog(
        summary=summary_of(world) if shelved else "",
        query=want.words,
        read_again=f"{base}/backlog?read=1",
        every=filters.every(found, want, base),
        filters=filters.chips(found, want, base),
        shelves=shelves_of(world, records) if shelved else (),
        empty=empty_of(shelved),
    )


def shelves_of(world: World, records: tuple[Record, ...]) -> tuple[Shelf, ...]:
    """The groups of items: each worth that has an item."""
    shelved = world.backlog
    if shelved is None:
        return ()
    return worth_shelves(world, records, shelved)


def worth_shelves(
    world: World, records: tuple[Record, ...], shelved: Shelved
) -> tuple[Shelf, ...]:
    """A group for each worth that has an item, in the order of `groups.BY_WORTH`."""
    kept = (
        (group, groups.worth_entries(shelved, group.key)) for group in groups.BY_WORTH
    )
    return tuple(
        Shelf(
            key=group.key,
            look=group.look,
            name=group.name,
            recessive=group.recessive,
            opens_first=group.key in folds.OPEN_FIRST,
            opened=folds.opened(group.key, world.viewer),
            entries=tuple(entry_of(world, records, entry) for entry in found),
        )
        for group, found in kept
        if found
    )


def empty_of(shelved: Shelved | None) -> str | None:
    """The words of a backlog that did not read or holds nothing; None for one with items."""
    if shelved is None:
        return NOT_READ.format(why="the status bar says why")
    if shelved.problem:
        return NOT_READ.format(why=shelved.problem)
    if shelved.entries:
        return None
    return NONE.format(folder=shelved.folder)
