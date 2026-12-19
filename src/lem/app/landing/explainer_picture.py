"""The picture of the explainer page of a pull request, `explainer/TIP/explainer.png` in the
task's folder, which the proposal puts on the pull request (`propose_picture.py`).

The picture counts only when it reads as a whole PNG: Pillow's `Image.open` reads its header, and
`verify` its data, with no pixel kept; a broken file raises `OSError` or `SyntaxError`, and one
over Pillow's bound of pixels `DecompressionBombError`.
"""

from typing import IO, TYPE_CHECKING

from PIL import Image

from lem.app.landing import explainer_files
from lem.model.landing import explainer, explainer_row

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.base import Moment


def picture_path(folder: Path, tip: str) -> Path:
    """The picture of the page of the tip `tip` in the task's folder `folder`."""
    return folder / explainer_files.named(tip, explainer.PICTURE)


def picture_reads(path: Path | IO[bytes]) -> bool:
    """Whether the file at `path`, or the bytes it reads, read as a whole PNG picture."""
    try:
        with Image.open(path) as image:
            kind = image.format
            image.verify()
    except OSError, SyntaxError, Image.DecompressionBombError:
        return False
    return kind == "PNG"


def kept(folder: Path, tip: str) -> bool:
    """Whether the page of `tip` is there in the task's folder `folder`, and its picture reads
    beside it: a record that says made counts only with both, since a hand may delete a file
    after it."""
    page = explainer_files.page_path(folder, tip)
    return page.is_file() and picture_reads(picture_path(folder, tip))


def unready(folder: Path, tip: str, landing_round: int, now: Moment) -> str | None:
    """Why the page and the picture of `tip` in the task's folder `folder` are not made in the
    landing's round `landing_round`, or None."""
    page = explainer_files.page_of(folder, tip, now)
    reads = picture_reads(picture_path(folder, tip))
    why = explainer_row.unready(page, tip, landing_round, picture=reads)
    if why is None and not explainer_files.page_path(folder, tip).is_file():
        return f"the explainer page of {tip} is not there"
    return why
