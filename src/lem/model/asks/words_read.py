"""The count of the words the owner reads of a text the session wrote for him: the count of
`wc -w`, with these exceptions.

A closed `<details>` counts nothing, its summary and the folds inside it too. A fold's tags are
no words, but in inline code they are text. A text whose folds do not all close is refused
(`balanced`), since a fold left open could hide every later word.

A fence's mark lines are no words, and the text inside counts. In a chart (`kind.DRAWN`) the
first line of words counts nothing and only a token with a letter counts, so a label costs its
words and an arrow costs none.
"""

import re
from typing import Literal

from lem.kernel.errors import Refusal
from lem.model.asks import kind
from lem.model.asks.fold_words import plain, prose
from lem.model.criteria import fences

# The limits in counted words are unmeasured estimates. Only the owner's next tasks show whether
# he reads a page of that length.
# One card of the criteria page: a flagged criterion or an obstacle.
CARD = 80
# The session's other text of the criteria page, outside the criteria, the cards and the closed
# folds.
CARDS_OTHER = 150
# A message the session writes whole, outside its closed folds: a plan's summary.
WHOLE = 300
# An ask of `lem ask put --file`, outside its closed folds (`word_parts.py`): its frame, the text
# before its first question and after its last, and each of its questions.
FRAME = 100
QUESTION = 120

LETTER = re.compile(r"[^\W\d_]")

# How a line counts: text outside a code fence, a line of code, a line of a chart, or a line
# that draws as no text (a fence's mark, a chart's first line of words).
type Read = Literal["prose", "code", "chart", "none"]
PROSE: Read = "prose"
CODE: Read = "code"
CHART: Read = "chart"
NONE: Read = "none"


def lettered(line: str) -> int:
    """The tokens of a chart's `line` that hold a letter."""
    return sum(1 for token in line.split() if LETTER.search(token))


def fence_reads(lines: list[str]) -> dict[int, Read]:
    """How each line of a code fence of `lines` counts, by its place: its marks count nothing,
    a chart its lettered tokens past its first line of words, and code its words."""
    reads: dict[int, Read] = {}
    for fence in fences.fences(lines):
        drawn = fence.word in kind.DRAWN
        inside = range(fence.first + 1, fence.last + 1)
        reads.update(dict.fromkeys(inside, CHART if drawn else CODE))
        reads[fence.first] = NONE
        if fences.closes(fence, lines[fence.last]):
            reads[fence.last] = NONE
        header = next((index for index in inside if lines[index].strip()), None)
        if drawn and header is not None:
            reads[header] = NONE
    return reads


def line_words(line: str, read: Read, folds: list[bool]) -> int:
    """The words of `line`, which counts as `read`, with `folds` the folds open around it."""
    if read == PROSE:
        return prose(line, folds)
    if any(folds) or read == NONE:
        return 0
    return lettered(line) if read == CHART else plain(line)


def walked_lines(lines: list[str], folds: list[bool]) -> list[int]:
    """The words a person reads of each line of `lines`, by its place, with `folds` the folds
    left open after the last."""
    reads = fence_reads(lines)
    return [
        line_words(line, reads.get(index, PROSE), folds)
        for index, line in enumerate(lines)
    ]


def walked(text: str) -> tuple[int, int]:
    """The words a person reads of `text`, and the number of its folds that no end closes."""
    folds: list[bool] = []
    return sum(walked_lines(text.splitlines(), folds)), len(folds)


def per_line(lines: list[str]) -> list[int]:
    """The words a person reads of each line of `lines`, by its place, each fold read from the
    first line: a line of a closed fold counts nothing, whatever part of the text it stands
    in."""
    return walked_lines(lines, [])


def counted(text: str) -> int:
    """The words a person reads of `text`: a whitespace split outside each closed `<details>`
    fold, with a code fence's marks left out and a chart counted by the tokens of it that hold a
    letter, past its first line of words."""
    return walked(text)[0]


def balanced(text: str, what: str, code: str) -> None:
    """Refuse `text`, which the refusal names as `what`, with the code `code`, when a
    `<details>` of it has no `</details>` after it: its words to the end would count nothing,
    and a page would fold them away."""
    unclosed = walked(text)[1]
    if not unclosed:
        return
    raise Refusal(
        code,
        f"{what} opens {unclosed} <details> fold(s) that no </details> closes",
        "close each fold with a line </details> after its detail, and put it again: nothing "
        "went out",
    )
