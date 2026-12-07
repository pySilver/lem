"""The page of a merge that is the owner's, made from its builder's two drafts: the page and its
Markdown version, which the builder writes in `explainer-draft/` of the task's folder, outside
`explainer/`, so no reader finds a page while it is made. `lem land explainer --made` folds the
Markdown into the page and writes it whole as `explainer/TIP/explainer.html`
(`app/tasks/explainer_draft.py`).
"""

from pathlib import Path

from lem.app.landing import explainer_files
from lem.app.tasks import explainer_draft
from lem.kernel import files
from lem.records.base import Frozen

# The folder of the builder's drafts in the task's folder.
DRAFTS = "explainer-draft"


class Drafts(Frozen, frozen=True, kw_only=True):
    """The builder's two drafts of a page it made: the page and its Markdown version."""

    page: Path
    markdown: Path


def drafts_of(folder: Path, tip: str) -> Drafts:
    """Where the builder writes its drafts of the page of `tip` in the task's folder
    `folder`."""
    draft = folder / DRAFTS / tip
    return Drafts(page=draft.with_suffix(".html"), markdown=draft.with_suffix(".md"))


def made(folder: Path, tip: str, drafts: Drafts) -> Path:
    """Write the page of `tip` from `drafts`, whole, and give its path; refused for drafts it
    cannot take, before any write."""
    body = explainer_draft.folded(drafts.page, drafts.markdown)
    path = explainer_files.page_path(folder, tip)
    path.parent.mkdir(parents=True, exist_ok=True)
    files.write_whole(path, body)
    return path
