"""Which view of the tab Artifacts a request asks for, and what each view reads of the task's
folder (tasks 2 and 3 of `docs/plans/2026-12-11-artifacts-tab-rethought.md`, the plan talk's
question 3).

- The page, the tab with no file named: the documents it draws (`task.md`, `merge-review.md`,
  and `criteria.md` while no approval is on record) and the title of each explainer page, which
  its cards show. It reads no body that places a picture on the map, and no file of the map.
- The list of all the task's files, at an address of its own (`addresses.list_href`): the bodies
  that place the pictures on the map, and no other.
- A named file: that file, and the bodies that place the pictures on the map, as the tab read
  them before the page.

`previews.py` and `explainer_titles.py` ask `reads_of`, and no other place tells the views apart.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING, Literal

import msgspec

from lem.board.views.artifacts import spots
from lem.board.views.panel import review

if TYPE_CHECKING:
    from lem.board.inputs.layout import Viewer
    from lem.records.task import Task

ARTIFACTS = "artifacts"
TASK_DOC = "task.md"

type TabView = Literal["page", "list", "file"]


class Reads(msgspec.Struct, frozen=True, kw_only=True):
    """What a view of the tab reads beside the file it shows: the page's documents, the
    explainer pages' titles, and the bodies that place the pictures on the map."""

    documents: bool
    titles: bool
    pictures: bool


READS = MappingProxyType(
    {
        "page": Reads(documents=True, titles=True, pictures=False),
        "list": Reads(documents=False, titles=False, pictures=True),
        "file": Reads(documents=False, titles=False, pictures=True),
    }
)


def view_of(viewer: Viewer) -> TabView | None:
    """The view of the tab Artifacts that the request asks for, or None for another tab."""
    if viewer.tab != ARTIFACTS:
        return None
    if viewer.path:
        return "file"
    return "list" if viewer.all_files else "page"


def reads_of(viewer: Viewer) -> Reads | None:
    """What the request reads of the tab Artifacts, or None for another tab."""
    view = view_of(viewer)
    return None if view is None else READS[view]


def documents_of(task: Task) -> tuple[str, ...]:
    """The documents the page draws: `task.md`, the merge review, and the draft of the
    criteria while no approval is on record."""
    names = [TASK_DOC, review.NAME]
    if not task.criteria.approvals:
        names.append(spots.CRITERIA_DOC)
    return tuple(names)
