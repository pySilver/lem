"""Why the owner's Inbox would not show a picture of a message's text, or would refuse a file it
attaches, by a fact Lem reads before the send.

The Inbox shows a picture of its eight kinds up to 10 MB and 50 megapixels, and tells only the
sender of one it will not show (`images_not_shown`, Plannotator 0.29.18, `plannotator inbox
--help`, "Images in `body`"), so the owner would not know. It refuses the whole send for one
attachment it refuses: a folder, a file that is not a regular one, or a name of the dotenv
family (`recordInboxAttachments` and `isDotenvFileName` of Plannotator's source, read on
2026-12-05). A raster picture's width and height come from its header: Pillow's `Image.open`
decodes no pixel, and raises an `OSError` for a file that is no picture. An SVG has no pixel
size.
"""

import math
import re
import warnings
from typing import TYPE_CHECKING

from PIL import Image

if TYPE_CHECKING:
    from pathlib import Path

MEGABYTE = 1024 * 1024
MEGAPIXEL = 1000 * 1000
# The Inbox's bounds of a picture in a message's text, in megabytes and in megapixels
# (`MAX_REVIEW_IMAGE_PREVIEW_BYTES` and `_PIXELS` of Plannotator 0.29.18): over them, it does
# not show the picture.
MOST_MEGABYTES = 10
MOST_MEGAPIXELS = 50
LARGEST_BYTES = MOST_MEGABYTES * MEGABYTE
LARGEST_PIXELS = MOST_MEGAPIXELS * MEGAPIXEL
VECTOR = ".svg"
# A name of the dotenv family, which the Inbox never attaches (`isDotenvFileName`).
DOTENV = re.compile(r"(?:^|\.)env$|^\.envrc$|^\.env\.", re.IGNORECASE)
BYTES_MOST = f"the Inbox shows a picture of {MOST_MEGABYTES} MB at most"
PIXELS_MOST = f"the Inbox shows a picture of {MOST_MEGAPIXELS} megapixels at most"


def unshown(path: Path) -> str | None:
    """Why the Inbox does not show the picture at `path`; None when it does."""
    if not path.is_file():
        return "it is not a regular file"
    size = path.stat().st_size
    if size > LARGEST_BYTES:
        megabytes = tenths(size / MEGABYTE)
        return f"it is {megabytes} MB and {BYTES_MOST}"
    if path.suffix.lower() == VECTOR:
        return None
    return oversized(path)


def oversized(path: Path) -> str | None:
    """Why the raster picture at `path` does not show by its pixels, from its header alone."""
    try:
        width, height = measured(path)
    except Image.DecompressionBombError:
        return f"it is over {MOST_MEGAPIXELS} megapixels, and {PIXELS_MOST}"
    except OSError:
        return "it does not read as a picture"
    pixels = width * height
    if pixels <= LARGEST_PIXELS:
        return None
    megapixels = tenths(pixels / MEGAPIXEL)
    return (
        f"it is {width} × {height} pixels, {megapixels} megapixels, and {PIXELS_MOST}"
    )


def measured(path: Path) -> tuple[int, int]:
    """The width and height that the header of the picture at `path` names; Pillow's warning of
    a very large picture is no fault here, as the size is the check."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", Image.DecompressionBombWarning)
        with Image.open(path) as image:
            return image.size


def tenths(amount: float) -> str:
    """`amount` rounded up to one place (`14.2`), so that an amount over a bound never reads as
    the bound."""
    rounded = math.ceil(amount * 10) / 10
    return f"{rounded:.1f}"


def unattached(folder: Path, name: str) -> str | None:
    """Why the Inbox would refuse the file `name` of `folder`: a name of the dotenv family, as
    named or where it leads, a path outside the task's folder, none there, a folder, or not a
    regular file."""
    root = folder.resolve()
    named = root / name
    path = named.resolve()
    if dotenv(named) or dotenv(path):
        return "it has a .env name, which the Inbox never attaches"
    if not path.is_relative_to(root):
        return "it is outside the task's folder"
    if path.is_dir():
        return "it is a folder, which the Inbox does not attach"
    if not path.exists():
        return "it is not in the task's folder"
    return None if path.is_file() else "it is not a regular file"


def dotenv(path: Path) -> bool:
    """Whether the name of `path` is of the dotenv family."""
    return DOTENV.search(path.name) is not None
