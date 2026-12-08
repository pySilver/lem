"""How many `<details>` folds stand open around each line of a message, and where its first fold
opens, for the move of each chart of a fold to the top level (`fold_charts.py`).

A fold is a `<details>` tag outside a code fence and outside inline code (`fold_words.tags_of`),
open or closed: the Inbox draws no chart inside either. An end with no fold open closes nothing.
"""

from typing import TYPE_CHECKING

from lem.model.asks.fold_words import DETAILS, tags_of

if TYPE_CHECKING:
    import re

    from lem.model.criteria import fences


def rows_of(fence: fences.Fence) -> range:
    """The lines of `fence`, its marks too."""
    return range(fence.first, fence.last + 1)


def step(depth: int, tag: re.Match[str]) -> int:
    """The folds open after the tag `tag`, with `depth` open before it: one more after a
    `<details>`, one less after its end, and as many after a `<summary>`."""
    if tag["name"].lower() != DETAILS:
        return depth
    if tag["end"]:
        return max(0, depth - 1)
    return depth + 1


def deeper(depth: int, line: str) -> int:
    """How many folds stand open after `line`, with `depth` open before it."""
    for tag in tags_of(line):
        depth = step(depth, tag)
    return depth


def depths(lines: list[str], found: tuple[fences.Fence, ...]) -> list[int]:
    """How many folds stand open around each line of `lines`, before its own tags; a line of a
    code fence of `found` opens and closes none."""
    code = {row for fence in found for row in rows_of(fence)}
    open_at: list[int] = []
    depth = 0
    for index, line in enumerate(lines):
        open_at.append(depth)
        if index not in code:
            depth = deeper(depth, line)
    return open_at


def first_fold(open_at: list[int]) -> int | None:
    """The line that opens the first fold, of the depths `open_at` of each line; None with no
    fold."""
    opened = (row for row, depth in enumerate(open_at) if depth)
    first = next(opened, None)
    return None if first is None else first - 1
