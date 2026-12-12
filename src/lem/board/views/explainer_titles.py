"""The title of each explainer page of a task (`panel/explainers.py`, `explainer_view.py`): the
words of its `<title>`, read from the first bytes of its file, with its entities read and its
spaces made one. The Overview and the page of the tab Artifacts (`artifacts/reads.py`) read the
titles of the pages they list, and of no other file."""

import html
import re
from typing import TYPE_CHECKING

from lem.board.views import folder
from lem.board.views.artifacts import reads
from lem.board.views.panel import explainers

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.inputs.layout import Viewer
    from lem.board.views.world import Seen

# The title of each explainer page of a task's folder, by its path.
type Titles = tuple[tuple[str, str], ...]

# The bytes of a page read for its title: the pages of Lem's own tasks have it at byte 132
# (`grep -bo` of `.lem/state/tasks/*/explainer/*/explainer.html`, 2026-12-07); the rest is a
# guess with room for a long head.
HEAD = 65_536
TITLE = re.compile(
    r"<title\b[^>]*>(?P<words>.*?)</title\s*>", re.IGNORECASE | re.DOTALL
)


def title_in(head: bytes) -> str | None:
    """The words of the page's `<title>` in the first bytes `head` of its file; None with no
    title or an empty one."""
    found = TITLE.search(head.decode(errors="replace"))
    if found is None:
        return None
    words = " ".join(html.unescape(found["words"]).split())
    return words or None


def pages_of(seen: Seen, viewer: Viewer) -> tuple[str, ...]:
    """The path of each explainer page of the task's folder, in its order, for the Overview
    and the Artifacts page, which list them with their titles and times; none for any other
    page."""
    if not listed(viewer):
        return ()
    return tuple(path for path in seen.files if explainers.name_of(path))


def titles_at(where: Path, pages: tuple[str, ...]) -> Titles:
    """The title of each explainer page `pages` of the task's folder `where`, by its path; a
    page with none, or one that does not read, is left out."""
    found = ((path, title_at(where, path)) for path in pages)
    return tuple((path, title) for path, title in found if title)


def title_at(where: Path, path: str) -> str | None:
    """The title of the page at `path` in the folder `where`, or None."""
    head = folder.head_of(where, path, HEAD)
    return title_in(head) if head else None


def listed(viewer: Viewer) -> bool:
    """Whether the page of `viewer` lists the explainer pages: the Overview, or the view of the
    tab Artifacts that reads their titles."""
    shown = reads.reads_of(viewer)
    return viewer.tab == "overview" or (shown is not None and shown.titles)
