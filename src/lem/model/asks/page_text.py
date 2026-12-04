"""The text of a page an ask opens at the Mac, and the keys of the questions it shows
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "One answer, wherever it comes from": a
page opened again with only the open questions is a new page with its own list).

The page shows the ask's stored file with each question that no longer waits taken out whole,
from its opener's line to its `:::` line. A line inside a code fence opens and closes no block,
as `reading.py` reads the file, so a chart inside a block goes with its block. Plannotator
numbers a page's blocks from 1 in their order (`### Q1. PROMPT`), so the page's keys are the
numbers in the ask of the blocks it keeps, in that order (`page_open.py`).
"""

from lem.model.asks import reading
from lem.model.criteria import fences

# The first and the last line of one question block.
type Span = tuple[int, int]


def bound_at(line: str, *, inside: bool) -> bool:
    """Whether `line` ends the block it is `inside`, or opens one when it is inside none."""
    if inside:
        return line.strip() == reading.END
    return reading.OPENER.fullmatch(line.rstrip()) is not None


def bounds(lines: list[str], fenced: frozenset[int]) -> list[int]:
    """The number of each line outside a code fence that opens a block or ends one, in the
    order a reader meets them: an opener, then its end, then the next opener."""
    found: list[int] = []
    for index, line in enumerate(lines):
        inside = len(found) % 2 == 1
        if index not in fenced and bound_at(line, inside=inside):
            found.append(index)
    return found


def spans(lines: list[str], fenced: frozenset[int]) -> tuple[Span, ...]:
    """The first and the last line of each question block of `lines`, in order; a block that
    never closed runs to the end of the text."""
    found = bounds(lines, fenced)
    if len(found) % 2:
        found.append(len(lines) - 1)
    firsts, lasts = found[::2], found[1::2]
    return tuple(zip(firsts, lasts, strict=True))


def dropped(found: tuple[Span, ...], keep: frozenset[int]) -> frozenset[int]:
    """The lines of each block whose number `keep` does not name."""
    numbered = enumerate(found, start=1)
    gone = [span for number, span in numbered if number not in keep]
    return frozenset(index for span in gone for index in lines_of(span))


def lines_of(span: Span) -> range:
    """The numbers of the lines of one block, its first and its last too."""
    first, last = span
    return range(first, last + 1)


def shown(text: str, keep: frozenset[int], where: str) -> str:
    """`text`, the ask's file `where`, with only the blocks whose numbers `keep` names."""
    lines = text.splitlines(keepends=True)
    gone = dropped(spans_of(lines, where), keep)
    kept = [line for index, line in enumerate(lines) if index not in gone]
    return "".join(kept)


def spans_of(lines: list[str], where: str) -> tuple[Span, ...]:
    """The blocks of `lines`, each line with its end, of the file `where`."""
    bare = [line.rstrip("\n") for line in lines]
    return spans(bare, fences.fenced(bare, where))
