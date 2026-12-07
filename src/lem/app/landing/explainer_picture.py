"""The picture of the explainer page of a pull request, `explainer/TIP/explainer.png` in the
task's folder, which the proposal puts on the pull request (`propose_picture.py`).

The picture counts only when it reads as a whole PNG: Pillow's `Image.open` reads its header, and
`verify` its data, with no pixel kept; a broken file raises `OSError` or `SyntaxError`, and one
over Pillow's bound of pixels `DecompressionBombError`.
"""

from typing import TYPE_CHECKING

from PIL import Image

from lem.app.landing import explainer_files
from lem.model.landing import explainer

if TYPE_CHECKING:
    from pathlib import Path


def picture_path(folder: Path, tip: str) -> Path:
    """The picture of the page of the tip `tip` in the task's folder `folder`."""
    return folder / explainer_files.named(tip, explainer.PICTURE)


def picture_reads(path: Path) -> bool:
    """Whether the file at `path` reads as a whole PNG picture."""
    try:
        with Image.open(path) as image:
            kind = image.format
            image.verify()
    except OSError, SyntaxError, Image.DecompressionBombError:
        return False
    return kind == "PNG"
