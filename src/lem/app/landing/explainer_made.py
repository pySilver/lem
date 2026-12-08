"""The page of a pull request, made from its builder's drafts: the page, its Markdown version and
its picture, which the builder writes in `explainer-draft/` of the task's folder, outside
`explainer/`, so no reader finds a page or a picture while it is made. `lem land explainer --made`
folds the Markdown into the page and writes it whole as `explainer/TIP/explainer.html`
(`app/tasks/explainer_draft.py`), and the picture whole as `explainer/TIP/explainer.png`, once it
reads as a PNG (`explainer_picture.picture_reads`).
"""

from pathlib import Path

from lem.app.landing import explainer_files, explainer_picture
from lem.app.tasks import explainer_draft
from lem.kernel import files
from lem.kernel.errors import Refusal
from lem.records.base import Frozen

# The folder of the builder's drafts in the task's folder.
DRAFTS = "explainer-draft"
CODE = "explainer-picture"


class Drafts(Frozen, frozen=True, kw_only=True):
    """The builder's drafts of a page it made: the page, its Markdown version, and its picture
    (none for the page of a pull request that Lem 0.4.26 opened, which gets no picture)."""

    page: Path
    markdown: Path
    picture: Path | None = None


def drafts_of(folder: Path, tip: str) -> Drafts:
    """Where the builder writes its drafts of the page of `tip` in the task's folder
    `folder`."""
    draft = folder / DRAFTS / tip
    return Drafts(
        page=draft.with_suffix(".html"),
        markdown=draft.with_suffix(".md"),
        picture=draft.with_suffix(".png"),
    )


def made(folder: Path, tip: str, drafts: Drafts) -> Path:
    """Write the page of `tip` from `drafts`, whole, then its picture, and give the page's path;
    refused for drafts it cannot take, before any write."""
    body = explainer_draft.folded(drafts.page, drafts.markdown)
    picture = picture_bytes(drafts.picture)
    path = explainer_files.page_path(folder, tip)
    path.parent.mkdir(parents=True, exist_ok=True)
    files.write_whole(path, body)
    if picture is not None:
        files.write_whole(explainer_picture.picture_path(folder, tip), picture)
    return path


def picture_bytes(picture: Path | None) -> bytes | None:
    """The bytes of the picture `picture`, or None for none; refused for a file that does not
    read as a PNG."""
    if picture is None:
        return None
    if not explainer_picture.picture_reads(picture):
        raise Refusal(
            CODE,
            f"{picture} does not read as a PNG picture",
            "the builder takes the page's picture again as a PNG at that path, with "
            "take-screenshot, then this runs again",
        )
    return picture.read_bytes()
