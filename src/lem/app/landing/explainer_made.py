"""The page of a pull request, made from its builder's drafts: the page and its Markdown version,
which the builder writes in `explainer-draft/` of the task's folder, outside `explainer/`, so no
reader finds a page while it is made. `lem land explainer --made` folds the Markdown into the page
(`app/tasks/explainer_draft.py`) and, for a proposal's page, takes its picture itself: it writes
the folded page to a file of its own in `explainer-draft/`, which the browser of
`adapters/browser_picture.py` shows at 1440 by 900. Only when the picture reads as a PNG
(`explainer_picture.picture_reads`) does it write the page whole as `explainer/TIP/explainer.html`
and the picture whole as `explainer/TIP/explainer.png`. A picture a builder still writes in the
drafts' folder is not read: the picture is always of the page Lem keeps.
"""

import io
import os
from pathlib import Path

from lem.adapters import browser_picture
from lem.app.landing import explainer_files, explainer_picture
from lem.app.tasks import explainer_draft
from lem.kernel import files
from lem.records.base import Frozen

# The folder of the builder's drafts in the task's folder.
DRAFTS = "explainer-draft"
# The folded page whose picture Lem takes, in the drafts' folder, by the tip.
PICTURED = "{0}-pictured.html"
# The fix of a picture Lem could not take, after its cause.
FIX = "lem doctor names the browser it found, or the line to install one, in its row browser"


class Drafts(Frozen, frozen=True, kw_only=True):
    """The builder's drafts of a page it made: the page and its Markdown version."""

    page: Path
    markdown: Path


def drafts_of(folder: Path, tip: str) -> Drafts:
    """Where the builder writes its drafts of the page of `tip` in the task's folder
    `folder`."""
    draft = folder / DRAFTS / tip
    return Drafts(page=draft.with_suffix(".html"), markdown=draft.with_suffix(".md"))


def made(folder: Path, tip: str, drafts: Drafts, *, pictured: bool) -> Path:
    """Write the page of `tip` from `drafts`, whole, and with `pictured` the picture Lem takes of
    it, and give the page's path; refused for drafts it cannot take, and
    `browser_picture.NoPictureError` for a picture not made, before any write under
    `explainer/`."""
    body = explainer_draft.folded(drafts.page, drafts.markdown)
    picture = taken(folder, tip, body) if pictured else None
    path = explainer_files.page_path(folder, tip)
    path.parent.mkdir(parents=True, exist_ok=True)
    files.write_whole(path, body)
    if picture is not None:
        files.write_whole(explainer_picture.picture_path(folder, tip), picture)
    return path


def taken(folder: Path, tip: str, body: bytes) -> bytes:
    """The picture of the folded page `body` of `tip`, from a file of its own in the drafts'
    folder, which stays there beside the builder's drafts; `browser_picture.NoPictureError`
    for none that reads as a PNG."""
    page = folder / DRAFTS / PICTURED.format(tip)
    page.parent.mkdir(parents=True, exist_ok=True)
    files.write_whole(page, body)
    picture = browser_picture.picture_of(page, os.environ)
    if not explainer_picture.picture_reads(io.BytesIO(picture)):
        raise browser_picture.NoPictureError(
            "the browser's picture does not read as a PNG"
        )
    return picture


def unmade_why(error: browser_picture.NoPictureError) -> str:
    """The why of a page given up for the picture Lem could not take, as `error` says."""
    return f"Lem could not take the picture of the page: {error}; {FIX}"
