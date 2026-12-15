"""The tags of an item on the Backlog view (`board_pages.backlog_item` on `main`): the task that
holds it, that it cannot be read, and how old it is."""

from typing import TYPE_CHECKING

from lem.board.inputs.parts import Chip
from lem.board.views.backlog.days import days_old

if TYPE_CHECKING:
    from datetime import datetime, tzinfo

    from lem.board.views.backlog_read import Entry
    from lem.records.record import Record

UNREADABLE = Chip(
    label="cannot be read",
    look="bad",
    title="The file of this item is a link to nothing, a folder, or not readable",
)


def tags(
    entry: Entry, held: Record | None, now: datetime, zone: tzinfo
) -> tuple[Chip, ...]:
    """The item's tags, in their order on its line."""
    unread = None if entry.bad is None else UNREADABLE
    holding = None if held is None else holder_tag(held)
    marks = (holding, unread, age_tag(entry, now, zone))
    return tuple(tag for tag in marks if tag is not None)


def age_tag(entry: Entry, now: datetime, zone: tzinfo) -> Chip | None:
    """How old the item is, from the day of its `added`: `today`, `3 d`."""
    days = days_old(entry.added_on, now, zone)
    if days is None:
        return None
    said = f"{days} d" if days else "today"
    return Chip(label=said, title=f"added {entry.added_on}")


def holder_tag(held: Record) -> Chip:
    """The tag of the task that builds the item."""
    slug = held.task.slug
    return Chip(
        label=f"held by {slug}", look="lead", title=f"The task {slug} builds this item"
    )
