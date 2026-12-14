"""The backlog's groups and who holds an item (`BY_WORTH`, `worth_of` and `worth_items` of
`board_model` on `main`).

Every item of the backlog, of its folder or one the owner's Keep wrote, is in the group of the
worth it gives itself, and in No verdict in the item when it gives none. An open task that
started from an item holds it.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING, NamedTuple

from lem.board.views.rule import ENDED

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from lem.board.inputs.backlog import Worth
    from lem.board.inputs.text import Look
    from lem.board.views.backlog_read import Entry, Shelved
    from lem.records.record import Record


class Group(NamedTuple):
    """A group of the backlog by worth: its key, its name, its look, and whether it stands
    back."""

    key: Worth
    name: str
    look: Look
    recessive: bool = False


UNSET: Worth = "unset"
BY_WORTH = (
    Group("yes", "Worth doing", "gate"),
    Group("later", "Later", "you"),
    Group(UNSET, "No verdict in the item", "quiet"),
    Group("no", "Decided against", "quiet", recessive=True),
)

# The worths an item may give itself; any other word, or none, is `unset`.
WORTHS: Mapping[str, Worth] = MappingProxyType(
    {group.key: group.key for group in BY_WORTH if group.key != UNSET}
)


def worth_of(entry: Entry) -> Worth:
    """The worth the item gives itself, `unset` for none or a word the board does not
    know."""
    return WORTHS.get(entry.worth or "", UNSET)


def holder(records: Iterable[Record], path: str) -> Record | None:
    """The open task that started from the item at `path`, or None."""
    holding = (
        record
        for record in records
        if record.task.backlog_item == path and record.task.status not in ENDED
    )
    return next(holding, None)


def worth_entries(shelved: Shelved, key: Worth) -> tuple[Entry, ...]:
    """The items of the group `key`, in the order of the read."""
    return tuple(entry for entry in shelved.entries if worth_of(entry) == key)
