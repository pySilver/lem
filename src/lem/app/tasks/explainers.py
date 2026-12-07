"""`lem task explainer`: the explainer page of an approval, placed in the task's folder as
`explainer/KIND-N.html` with its Markdown version inside (`model/task/explainers.py`), and the
board's addresses of it (`model/task/explainer_address.py`).

The page takes the next free number of its kind by a write that takes a free name only
(`kernel/files.write_new`), so two pages made at once never take one name, and a reader finds the
page whole or not at all. The command says the page's name, which the ask or the stop that
carries it names, its absolute path, and the board's addresses of it.
"""

from pathlib import Path

import msgspec

from lem.app.tasks import explainer_draft
from lem.kernel import files
from lem.model.landing.explainer import FOLDER
from lem.model.task import explainer_address, explainers
from lem.records.base import Frozen
from lem.store import guard, places, tasks


class Draft(Frozen, frozen=True, kw_only=True):
    """The page the skill made, its Markdown version, and the kind of approval it is for."""

    kind: explainers.Kind
    page: Path
    markdown: Path


class Placed(Frozen, frozen=True, kw_only=True):
    """The page as Lem placed it: its name in `explainer/`, its kind, its absolute path, and the
    board's addresses of it (None while no board server runs, and `tailnet` None while its
    door is closed)."""

    name: str
    kind: explainers.Kind
    path: str
    board: str | None = None
    tailnet: str | None = None


def written(folder: Path, kind: explainers.Kind, body: bytes) -> Path:
    """Write `body` as the next free page of `kind` in `folder`, the task's `explainer/`."""
    folder.mkdir(parents=True, exist_ok=True)
    while True:
        names = (path.name for path in folder.iterdir())
        path = folder / explainers.name_of(kind, explainers.next_number(names, kind))
        if files.write_new(path, body):
            return path


def placed(
    state: Path, slug: str, draft: Draft, bases: explainer_address.Bases | None
) -> Placed:
    """Place the page of `draft` in the task `slug`, and say where it is; refused for a task
    that is not here and for a draft that cannot be taken, before any write."""
    guard.writable(state)
    tasks.read(state, slug)
    body = explainer_draft.folded(draft.page, draft.markdown)
    path = written(places.task_folder(state, slug) / FOLDER, draft.kind, body)
    found = Placed(name=path.name, kind=draft.kind, path=str(path))
    if bases is None:
        return found
    shown = explainer_address.addresses(bases, slug, path.name)
    return msgspec.structs.replace(found, board=shown.local, tailnet=shown.tailnet)


def pages_of(folder: Path) -> list[Path]:
    """The pages of the approvals and stops of the task whose folder is `folder`
    (`explainer/KIND-N.html`), by their names; no page of a merge (`explainer/TIP/`)."""
    found = (folder / FOLDER).glob(f"*{explainers.SUFFIX}")
    return sorted(path for path in found if explainers.parsed(path.name) is not None)
