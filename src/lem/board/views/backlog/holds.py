"""What the owner may do with an item of the Backlog view (`board_pages.backlog_item` on
`main`): copy the line that starts a task from it in a session, and for a reviewer's item that
waits for him, the line that drops it; and see the task that builds it, beside the start line,
which Lem refuses while that task holds the item (decision 7 of
`docs/plans/2026-12-06-board-quirks-copy-mark-and-spacing.md`).

The start line is `/lem new` and the path as it is, whatever its characters: `lem task open`
takes the whole ask as the item when it is the path of one (`app/tasks/named_item.py`). The drop
line is a line of the shell, so its path is quoted where the shell would split or read it."""

import shlex
from typing import TYPE_CHECKING

from lem.board.inputs.backlog import Holds
from lem.board.inputs.names import task_href
from lem.board.inputs.parts import Link
from lem.board.views.backlog.groups import refuted
from lem.records.holds import Parked

if TYPE_CHECKING:
    from lem.board.inputs.layout import Viewer
    from lem.board.views.backlog_read import Entry
    from lem.records.record import Record

HELD_REVIEWER = (
    "It leaves the backlog with that task's landing, and is undecided again when the task "
    "is dropped."
)
HELD_FOLDER = "Lem refuses its start command until that task is dropped."
WAITS = (
    "Start a task from it in a session at the Mac. To drop it, ask a session, or run the drop "
    "command: the day's record of the proposals keeps the drop, so no later reviewer proposes "
    "it again."
)


def holds_of(viewer: Viewer, entry: Entry, held: Record | None) -> Holds:
    """What the owner may do with the item `entry`, which the task `held` may build."""
    path = entry.path
    typed = f"/lem new {path}"
    if held is not None:
        return held_holds(viewer, entry, held, typed)
    waits = entry.reviewer and not refuted(entry)
    return Holds(
        typed=typed,
        drop=f"lem proposals drop {shlex.quote(path)}" if waits else None,
        note=WAITS if waits else None,
    )


def held_holds(viewer: Viewer, entry: Entry, held: Record, typed: str) -> Holds:
    """The task that builds the item, with its state and when the item comes back, beside
    the start line `typed`."""
    task = held.task
    word = "parked" if isinstance(task.hold, Parked) else task.status
    rest = HELD_REVIEWER if entry.reviewer else HELD_FOLDER
    href = task_href(viewer.base, task.slug, under="backlog")
    return Holds(
        held_by=Link(href=href, label=task.slug, frame=True),
        held=f"({word}) builds this item. {rest}",
        typed=typed,
    )
