"""How old a backlog item is, from the day of its `added` (`board_pages.days_old` on
`main`)."""

import re
from datetime import date
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import datetime, tzinfo

DAY = re.compile(r"\d{4}-\d{2}-\d{2}")


def days_old(added: str | None, now: datetime, zone: tzinfo) -> int | None:
    """How many whole days lie between the item's day and the day of `now` in the board's
    zone, 0 for a day not past yet; None for no day. Dates, not hours, so that a change of
    the zone's offset between the two days moves no count."""
    day = day_of(added)
    if day is None:
        return None
    return max(0, (now.astimezone(zone).date() - day).days)


def day_of(added: str | None) -> date | None:
    """The day of an item's `added`, or None when it names no day."""
    if added is None or not DAY.fullmatch(added):
        return None
    try:
        return date.fromisoformat(added)
    except ValueError:
        return None
