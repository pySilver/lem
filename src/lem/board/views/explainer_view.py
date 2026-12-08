"""What the view of one explainer page over the whole board shows (`board/explainer_page.py`;
criterion 7 of `docs/plans/2026-12-07-explainer-at-each-approval.md`): the page's title and what
it is for, the way back to the task's panel over the view the address names with `?in=`, "Copy
path" with the page's absolute path on the machine that serves it, and the page itself in the
sandboxed frame of the task's raw route (`taskfiles.raw`).
"""

from typing import TYPE_CHECKING, cast
from urllib.parse import quote

from lem.board.inputs.explainer import ExplainerView
from lem.board.inputs.names import task_href, title_of
from lem.board.views import explainer_titles
from lem.board.views.artifacts.addresses import encoded
from lem.board.views.panel import explainers
from lem.model.landing.explainer import FOLDER
from lem.records.base import Frozen
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.inputs.text import View

# The views a task's panel opens over, other than the kanban, which an address leaves out.
VIEWS = frozenset(("waits", "backlog", "activity", "done"))


class Asked(Frozen, frozen=True, kw_only=True):
    """What the address asks for: the workspace's base (`/HOST/WORKSPACE`), the task, the page's
    name inside its `explainer/` folder, and the view under the panel (`?in=`, None with
    none)."""

    base: str
    slug: str
    name: str
    under: str | None = None


def relative(name: str) -> str | None:
    """The path in the task's folder of the explainer page `name`, or None when `name` is no
    explainer page."""
    return f"{FOLDER}/{name}" if explainers.kind_of(name) else None


def view_of(state: Path, asked: Asked, body: bytes) -> ExplainerView | None:
    """The view of the page `asked` of a task of the state folder `state`, whose file holds
    `body`; None when it is no explainer page."""
    name = asked.name
    kind = explainers.kind_of(name)
    if kind is None:
        return None
    task = f"{asked.base}/tasks/{quote(asked.slug, safe='')}"
    under = cast("View", asked.under) if asked.under in VIEWS else "tasks"
    host = asked.base.rpartition("/")[0]
    return ExplainerView(
        title=explainer_titles.title_in(body[: explainer_titles.HEAD]) or name,
        kind=kind,
        task=title_of(asked.slug),
        path=str(places.task_folder(state, asked.slug) / FOLDER / name),
        frame=f"{task}/raw/{FOLDER}/{encoded(name)}",
        back=task_href(asked.base, asked.slug, None, under),
        assets=f"{host}/assets",
    )
