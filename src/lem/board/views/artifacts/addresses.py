"""The addresses of a task's files on the board (`board_pages.task_href` with a file, and the
server's `raw_href` and `media_href` on `main`): the tab Artifacts, which opens on the map of the
task's files, the tab with its fold "All files" open, a file on the tab, a page of the folder on
its own, an explainer page over the whole board, and the folder of the task's pictures. Each part
of a path is encoded, and an address on the tab ends in a slash, so that none ends in an
extension Turbo refuses to visit; the viewer of a request takes that slash off the file it names
(`board/pages/viewer.py`, `file_of`).

The address of the fold open is the tab's with the query `files=all` (`list_href`): a task
folder may hold a file of any name, and no file's address has a query, so no file can take it
(the plan's decisions, `docs/plans/2026-12-11-artifacts-tab-rethought.md`)."""

from typing import TYPE_CHECKING
from urllib.parse import quote

from lem.board.inputs.names import task_href
from lem.board.inputs.parts import Link
from lem.model.landing.explainer import FOLDER

if TYPE_CHECKING:
    from lem.board.inputs.text import Href
    from lem.board.views.world import World

ARTIFACTS = "artifacts"
# The query of the tab with its fold "All files" open, which the viewer reads (`viewer.py`).
LIST_KEY = "files"
LIST_VALUE = "all"


def encoded(path: str) -> str:
    """Each part of `path` encoded, the slashes between them kept."""
    parts = (quote(part, safe="") for part in path.split("/"))
    return "/".join(parts)


def tab_href(world: World, slug: str, path: str | None = None) -> Href:
    """The tab Artifacts of task `slug`, with the file `path` shown, over the page's view."""
    tab = f"{ARTIFACTS}/{encoded(path)}/" if path else ARTIFACTS
    return task_href(world.viewer.base, slug, tab, world.viewer.view)


def list_href(world: World, slug: str) -> Href:
    """The tab Artifacts of task `slug` with its fold "All files" open and no file named, so
    that a wide screen shows the file the tab opens on beside it, over the page's view."""
    tab = tab_href(world, slug)
    joint = "&" if "?" in tab else "?"
    return f"{tab}{joint}{LIST_KEY}={LIST_VALUE}"


def raw_href(world: World, slug: str, path: str) -> Href:
    """A file of the task's folder as it is, for a frame or a tab of its own."""
    task = media_href(world, slug).removesuffix("media/")
    named = encoded(path)
    return f"{task}raw/{named}"


def explainer_href(world: World, slug: str, name: str) -> Href:
    """The view over the whole board of the explainer page `name`, its path inside the task's
    `explainer/` folder, whose way back opens the task over the page's view; without that view,
    the address is `model/task/explainer_address.py`'s."""
    task = media_href(world, slug).removesuffix("media/")
    view = world.viewer.view
    under = "" if view == "tasks" else f"?in={view}"
    return f"{task}{FOLDER}/{encoded(name)}{under}"


def media_href(world: World, slug: str) -> Href:
    """The folder of the task's pictures, which a document's pictures start from."""
    base, task = world.viewer.base, quote(slug)
    return f"{base}/tasks/{task}/media/"


def file_link(world: World, slug: str, path: str, label: str, title: str) -> Link:
    """A link that opens the file `path` on the tab Artifacts, in the task's panel."""
    href = tab_href(world, slug, path)
    return Link(href=href, label=label, title=title, frame=True)
