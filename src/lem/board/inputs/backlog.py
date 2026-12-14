"""The view Backlog, `/HOST/WORKSPACE/backlog`: the backlog's items by the worth each gives
itself, with the filter of the address and its chips."""

from typing import Literal

from lem.board.inputs.parts import Chip, Document, Input, Link
from lem.board.inputs.text import Href, Inline, Look, Plain

# The worth an item gives itself, and `unset` for one that gives none.
type Worth = Literal["yes", "later", "unset", "no"]


class Holds(Input, frozen=True, kw_only=True):
    """What the owner may do with an item: the line that starts a task from it in a session,
    which a button copies; and the task that builds it with the words after it (`(parked)
    builds this item.`), beside the start line that Lem refuses while that task holds the
    item."""

    held_by: Link | None = None
    held: Plain | None = None
    typed: Plain


class Entry(Input, frozen=True, kw_only=True):
    """An item: its key, its file's path from the main checkout's root, its title, its worth,
    its tags (`held by SLUG`, `today`), the place in the code it names and why that place no
    longer resolves, its text, and what the owner may do with it."""

    key: Plain
    path: Plain
    title: Inline
    worth: Worth
    tags: tuple[Chip, ...] = ()
    where: Plain
    where_problem: Plain | None = None
    body: Document | None = None
    holds: Holds


class Shelf(Input, frozen=True, kw_only=True):
    """A group of items (`Worth doing`, `Later`, `No verdict in the item`, `Decided
    against`): its key, its look, its name and hover, whether it stands back, whether
    it opens on a device where the owner never opened or folded it, whether it is open as the
    page draws it (as he left it on this device, else as it opens first), and its items."""

    key: Plain
    look: Look
    name: Plain
    title: Plain | None = None
    recessive: bool = False
    opens_first: bool = False
    opened: bool = False
    entries: tuple[Entry, ...]


class Filter(Input, frozen=True, kw_only=True):
    """A chip of the filter: its key and the value it sets, its words and look, how many items
    it keeps, whether it is on, its address (a second press turns it off), and its hover."""

    key: Plain
    shown: Plain
    label: Plain
    look: Look | None = None
    count: int
    on: bool = False
    href: Href
    title: Plain


class Backlog(Input, frozen=True, kw_only=True):
    """The view: the line of what it holds (`2 items in docs/backlog · read 16:00`),
    the words of the filter's box, the address that reads the backlog again, the chip of every
    item and the chips of the filter, the shelves, and the words when it did not read or holds
    nothing."""

    summary: Plain
    query: Plain = ""
    read_again: Href
    every: Filter
    filters: tuple[Filter, ...] = ()
    shelves: tuple[Shelf, ...] = ()
    empty: Plain | None = None
