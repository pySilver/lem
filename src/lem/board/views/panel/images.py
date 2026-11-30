"""The images of a task's `media/` folder on its Overview, under the request: each picture that
no before-and-after pair holds (`shots.py` shows a pair, or the outcome's text its after), such
as the screenshots the owner gave with the words that started the task. A pair is not shown
twice."""

import re

from lem.board.inputs.task.cards import Picture
from lem.board.views.panel import shots

# A picture of the task's media folder, by its extension: the formats the board serves.
IMAGE = re.compile(r"^media/.+\.(?:png|jpe?g|gif|webp)$", re.IGNORECASE)
DIGITS = re.compile(r"(\d+)")


def images(files: shots.Files, media: str) -> tuple[Picture, ...]:
    """Each picture of `files` that no pair holds, from the folder of pictures `media`, in the
    order of its name with its numbers as numbers (`image-2` before `image-10`)."""
    held = shots.paired(files)
    found = (path for path in files if IMAGE.match(path) and path not in held)
    return tuple(image(path, media) for path in sorted(found, key=natural))


def image(path: str, media: str) -> Picture:
    """One picture, which opens at its full size, named by its file."""
    src = shots.address(path, media)
    return Picture(src=src, href=src, alt=path.removeprefix("media/"))


def natural(path: str) -> tuple[tuple[int, str], ...]:
    """The key that orders paths by their words and, in them, their numbers as numbers."""
    return tuple(rank(part) for part in DIGITS.split(path))


def rank(part: str) -> tuple[int, str]:
    """A part of a path as it orders: a number by its value, words by their letters."""
    if part.isdigit():
        return int(part), ""
    return 0, part.casefold()
