"""The parts of an ask whose words the owner reads, each with its own limit (criterion 8 of
`docs/plans/2026-12-11-visual-pages-for-criteria-and-questions.md`, its decisions 4 and 8): a page
of three questions holds up to 460 words, and one long question does not hide in a short page.

Its frame is the text before its first question, past its title, and the text after its last
question: `words_read.FRAME` together. Each question is its block and the text between it and the
block before it, and for question 1 the charts that stand just above its block, with only blank
lines between: `words_read.QUESTION`. So a chart placed just above its question counts to that
question. Each line counts as `words_read.per_line` counts it, its folds read over the whole text,
so a closed fold counts nothing in whatever part it stands.
"""

from typing import TYPE_CHECKING

from lem.model.asks import kind, words_read
from lem.model.criteria import fences
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.model.asks.blocks import Read

# The blocks of an ask, in order.
type Blocks = tuple[Read, ...]
FRAME = "the page's frame (its text before its first question and after its last)"


class Part(Frozen, frozen=True, kw_only=True):
    """One part of an ask: how a refusal names it, the words the owner reads of it, and its
    limit."""

    name: str
    words: int
    most: int


def chart_ends(lines: list[str]) -> dict[int, int]:
    """The first line of each chart of `lines` that closes, by its last line."""
    return {
        fence.last: fence.first
        for fence in fences.fences(lines)
        if fence.word in kind.DRAWN and fences.closes(fence, lines[fence.last])
    }


def charted_from(lines: list[str], opener: int, ends: dict[int, int]) -> int:
    """The first line of the charts that stand just above the line `opener`, with only blank
    lines between; `opener` when none does."""
    filled = [row for row in range(opener) if lines[row].strip()]
    last = filled[-1] if filled else None
    if last is None or last not in ends:
        return opener
    return charted_from(lines, ends[last], ends)


def question_parts(counts: list[int], start: int, read: Blocks) -> list[Part]:
    """Each question of the blocks `read`, with the words of `counts` from the end of the block
    before it, or for question 1 from the line `start`, to its own end."""
    # A block's `last` is its last line numbered from 1, the end of its rows numbered from 0.
    begins = [start, *(block.last for block in read[:-1])]
    return [
        Part(
            name=f"question {block.number}",
            words=sum(counts[begin : block.last]),
            most=words_read.QUESTION,
        )
        for begin, block in zip(begins, read, strict=True)
    ]


def parts_of(lines: list[str], read: Blocks) -> tuple[Part, ...]:
    """The frame of the ask of `lines`, whose blocks are `read`, then each of its questions,
    with the words the owner reads of each; none with no block."""
    if not read:
        return ()
    counts = words_read.per_line(lines)
    start = charted_from(lines, read[0].first - 1, chart_ends(lines))
    frame = frame_of(counts, start, read[-1])
    return (frame, *question_parts(counts, start, read))


def frame_of(counts: list[int], start: int, last: Read) -> Part:
    """The frame of an ask: the words of `counts` before the line `start`, and those after the
    end of its last block, `last`."""
    head = sum(counts[:start])
    words = head + sum(counts[last.last :])
    return Part(name=FRAME, words=words, most=words_read.FRAME)


def over(parts: tuple[Part, ...]) -> tuple[str, ...]:
    """Each part of `parts` past its limit, as a refusal names it."""
    return tuple(
        f"{part.name} has {part.words} words, {part.most} at most"
        for part in parts
        if part.words > part.most
    )
