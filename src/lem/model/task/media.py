"""The pictures of a task's `media/` folder and their Before and After pairs, by their paths in
the task's folder: `media/NAME-before.png` beside `media/NAME-after.png`, a pair with no before
being a view that is new.

Two readers take two lists of kinds. The board shows the pictures it serves (`BOARD`, the types
of `pictures.IMAGES`), on a task's Overview (`board/views/panel/shots.py` and `images.py`) and in
the merge agent's brief (`app/landing/merge_artifacts.py`). The owner's Inbox shows eight kinds
in a message's text (`INBOX`, `plannotator inbox --help`, "Images in `body`", Plannotator
0.29.18, 2026-12-05), so the merge question takes a `legend.svg` that the board does not show
(`addons/inbox/shown.py`).
"""

import re
from typing import TYPE_CHECKING

from lem.model.task.pictures import IMAGES

if TYPE_CHECKING:
    from collections.abc import Iterable

AFTER = "after"
BEFORE = "before"
# The kinds of picture of each reader, by the file's extension.
BOARD = frozenset(IMAGES)
INBOX = BOARD | frozenset((".svg", ".avif", ".bmp", ".ico"))
# A picture of the media folder, and one named as a side of a pair; the reader checks the suffix.
PICTURE = re.compile(r"^media/.+(?P<suffix>\.[^./]+)$")
SIDE = re.compile(
    r"^media/(?P<name>.+)-(?P<side>before|after)(?P<suffix>\.[^./]+)$", re.IGNORECASE
)
DIGITS = re.compile(r"(\d+)")
# The files of a task's folder, by their paths in it; a pair's sides, by `BEFORE` and `AFTER`.
type Files = Iterable[str]
type Sides = dict[str, str]


def picture(path: str, kinds: frozenset[str]) -> bool:
    """Whether `path` is a picture of the media folder of one of `kinds`."""
    found = PICTURE.match(path)
    return found is not None and found["suffix"].lower() in kinds


def pairs(files: Files, kinds: frozenset[str]) -> dict[str, Sides]:
    """The pictures of `files` named as a before or an after, by their name and side."""
    found: dict[str, Sides] = {}
    for path in files:
        named = SIDE.match(path)
        if named and named["suffix"].lower() in kinds:
            sides = found.setdefault(named["name"], {})
            sides[named["side"].lower()] = path
    return found


def shown_pairs(files: Files, kinds: frozenset[str]) -> dict[str, Sides]:
    """The pairs of `files` that have an after: a before alone is a picture of its own."""
    found = pairs(files, kinds)
    return {name: sides for name, sides in found.items() if AFTER in sides}


def paired(files: Files, kinds: frozenset[str]) -> frozenset[str]:
    """The paths of `files` that a pair with an after holds."""
    return frozenset(
        path for sides in shown_pairs(files, kinds).values() for path in sides.values()
    )


def others(files: Files, kinds: frozenset[str]) -> tuple[str, ...]:
    """Each picture of `files` that no pair holds, in the order of its name with its numbers as
    numbers (`image-2` before `image-10`)."""
    listed = tuple(files)
    held = paired(listed, kinds)
    found = (path for path in listed if picture(path, kinds) and path not in held)
    return tuple(sorted(found, key=natural))


def natural(path: str) -> tuple[tuple[int, str], ...]:
    """The key that orders paths by their words and, in them, their numbers as numbers."""
    return tuple(rank(part) for part in DIGITS.split(path))


def rank(part: str) -> tuple[int, str]:
    """A part of a path as it orders: a number by its value, words by their letters."""
    if part.isdigit():
        return int(part), ""
    return 0, part.casefold()
