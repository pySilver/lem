"""What the owner may do with an item of the Backlog view (`board_pages.backlog_item` on
`main`): see the task that builds it; else copy the line that starts a task from it in a
session, and for a reviewer's item that waits for him, the line that drops it."""

import re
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

# A path a line to type keeps as it is.
SAFE_PATH = re.compile(r"^[A-Za-z0-9._/-]+$")
HELD_REVIEWER = (
    "It leaves the backlog with that task's landing, and is undecided again when the task "
    "is dropped."
)
HELD_FOLDER = "Copy the start line again when that task is dropped."
WAITS = (
    "Start a task from it in a session at the Mac. To drop it, ask a session, or run the drop "
    "line: the day's record of the proposals keeps the drop, so no later reviewer proposes it "
    "again."
)
BAD_NAME = (
    "The name of this file has a character that a line to type would not keep. Start the "
    "task yourself in a session, with your own words."
)


def holds_of(viewer: Viewer, entry: Entry, held: Record | None) -> Holds:
    """What the owner may do with the item `entry`, which the task `held` may build."""
    if held is not None:
        return held_holds(viewer, entry, held)
    path = entry.path
    if not SAFE_PATH.fullmatch(path):
        return Holds(bad=BAD_NAME)
    waits = entry.reviewer and not refuted(entry)
    return Holds(
        typed=f"/lem new {path}",
        drop=f"lem proposals drop {path}" if waits else None,
        note=WAITS if waits else None,
    )


def held_holds(viewer: Viewer, entry: Entry, held: Record) -> Holds:
    """The task that builds the item, with its state, and when the item comes back."""
    task = held.task
    word = "parked" if isinstance(task.hold, Parked) else task.status
    rest = HELD_REVIEWER if entry.reviewer else HELD_FOLDER
    href = task_href(viewer.base, task.slug, under="backlog")
    return Holds(
        held_by=Link(href=href, label=task.slug, frame=True),
        held=f"({word}) builds this item. {rest}",
    )
