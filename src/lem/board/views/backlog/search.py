"""The backlog's rows of the search over every card (the items' part of `board_model.search_rows`
on `main`): the items of the backlog folder by their worth. Each opens the Backlog view at its
item."""

from typing import TYPE_CHECKING
from urllib.parse import quote

from lem.board.inputs.search import Found
from lem.board.views.backlog import groups

if TYPE_CHECKING:
    from lem.board.inputs.text import Href, Look
    from lem.board.views.backlog_read import Entry, Shelved

CHIP = "Backlog · {said}"


def search_rows(shelved: Shelved | None, base: Href) -> tuple[Found, ...]:
    """The item rows of the search, in its order; none with no read."""
    if shelved is None:
        return ()
    return tuple(
        row(entry, base, f"worth: {group.key}", group.look)
        for group in groups.BY_WORTH
        for entry in groups.worth_entries(shelved, group.key)
    )


def row(entry: Entry, base: Href, said: str, look: Look) -> Found:
    """The row of one item."""
    key = entry.key
    return Found(
        kind="item",
        key=key,
        title=" ".join(entry.title.split()),
        chip=CHIP.format(said=said),
        look=look,
        href=f"{base}/backlog#item-{quote(key, safe='')}",
    )
