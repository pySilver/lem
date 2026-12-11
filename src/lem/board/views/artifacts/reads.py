"""Which view of the tab Artifacts a request asks for, and what each view reads of the task's
folder (task 2 of `docs/plans/2026-12-11-artifacts-tab-rethought.md`, the plan talk's question 3).

- The page, the tab with no file named: the documents it draws (`task.md`, `merge-review.md`,
  and `criteria.md` while no approval is on record) and the title of each explainer page, which
  its cards show. It reads no body that places a picture on the map.
- A named file: the documents that place the pictures on the map, as today.

Each view also reads the file it shows (`previews.py`, `picked`): the named file, or, until the
page takes the place of `tab.first_of` (task 3), the file `first_of` picks.

`previews.py` and `explainer_titles.py` ask `reads_of`, and no other place tells the views apart.
The list of all the task's files is a third view, with an address of its own (task 3): it reads
the bodies that place the pictures and no other, and `view_of` and `READS` take it here.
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

type TabView = Literal["page", "file"]


class Reads(msgspec.Struct, frozen=True, kw_only=True):
    """What a view of the tab reads beside the file it shows: the page's documents, the
    explainer pages' titles, and the bodies that place the pictures on the map."""

    documents: bool
    titles: bool
    pictures: bool


READS = MappingProxyType(
    {
        "page": Reads(documents=True, titles=True, pictures=False),
        "file": Reads(documents=False, titles=False, pictures=True),
    }
)


def view_of(viewer: Viewer) -> TabView | None:
    """The view of the tab Artifacts that the request asks for, or None for another tab."""
    if viewer.tab != ARTIFACTS:
        return None
    return "file" if viewer.path else "page"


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
