"""The lines of a reply's Markdown as Plannotator's parser reads its fences (backticks only,
`packages/ui/utils/parser.ts` at the tag `v0.29.18`): which stand outside a fence, where each
heading of a level stands, and the lines under each."""

import re

FENCE = re.compile(r"\s*```")

type Block = tuple[str, list[str]]


def outside(lines: list[str]) -> list[bool]:
    """Whether each line of `lines` stands outside a fence."""
    flags: list[bool] = []
    fenced = False
    for line in lines:
        flags.append(not fenced)
        fenced ^= bool(FENCE.match(line))
    return flags


def placed(lines: list[str]) -> list[tuple[int, str]]:
    """Each line of `lines` that stands outside a fence, with where it stands."""
    flags = outside(lines)
    return [(index, line) for index, line in enumerate(lines) if flags[index]]


def starts_of(lines: list[str], prefix: str) -> list[int]:
    """Where each line that starts with `prefix` outside a fence stands in `lines`."""
    flags = outside(lines)
    return [
        index
        for index, line in enumerate(lines)
        if flags[index] and line.startswith(prefix)
    ]


def fenced_at(lines: list[str]) -> list[int]:
    """Where each line that opens or closes a fence stands in `lines`."""
    return [index for index, line in enumerate(lines) if FENCE.match(line)]


def split(lines: list[str], starts: list[int]) -> list[Block]:
    """The lines at each of `starts`, each with the lines under it up to the next one; none
    with no start."""
    ends = [*starts[1:], len(lines)] if starts else []
    return [
        (lines[start], lines[start + 1 : end])
        for start, end in zip(starts, ends, strict=True)
    ]
