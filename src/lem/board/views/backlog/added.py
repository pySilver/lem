"""Who added an item (`board_pages.added_line` on `main`): for a reviewer's item, which git
never holds, the reviewer and the day of its `added`; for an item of the backlog folder, no
line, since the board does not ask git who committed it."""

from typing import TYPE_CHECKING

from lem.board.inputs.backlog import Added
from lem.board.views.backlog.days import day_of

if TYPE_CHECKING:
    from lem.board.views.backlog_read import Entry

REVIEWER = "added by the reviewer of the proposals of the night, the retro and the scan"


def added_of(entry: Entry) -> Added | None:
    """The line of who added the item `entry`: the reviewer's, else none."""
    if not entry.reviewer:
        return None
    day = day_of(entry.added_on)
    return Added(said=f"{REVIEWER} on {day}" if day else REVIEWER)
