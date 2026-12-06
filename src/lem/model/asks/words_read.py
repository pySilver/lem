"""The count of the words a person reads of a text the session wrote for the owner, and the
limits of that text (criterion 6 of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`: a page he has to read is short,
or he approves it blind).

A word is what a whitespace split gives, the count of `wc -w`, with three exceptions:

- a closed fold, a `<details>` with no `open`, counts nothing from its opening tag to its closing
  one, its `<summary>` too: the page and the Inbox draw it closed (the probe of task 1), and he
  opens it only when he wants its detail. A fold inside a closed one is closed with it. The tags
  of a fold, `<details>` and `<summary>` with their ends, are no words;
- the lines of a code fence's marks (the line that opens it and the one that closes it) are no
  words, and its lines between count as text;
- in a fence that draws (`kind.DRAWN`), a chart, only a token that holds a letter counts, and its
  first line of words (`flowchart TD`) counts nothing: a node's or an edge's text costs its words,
  and an arrow costs none (the plan's decisions, "A fold is a `<details>` with no `open`, and a
  chart costs the words of its labels", and its plan talk, question 9).
"""

import re
from typing import Literal

from lem.model.asks import kind
from lem.model.criteria import fences

# The limits of the session's text, each in counted words. All three are unmeasured estimates,
# the task's decision 12 (decision-pages-put-the-decision-first, 2026-12-06): only the owner's
# next tasks show whether he reads a page of that length.
# One card of the criteria page: a flagged criterion or an obstacle.
CARD = 80
# The session's other text of the criteria page, outside the criteria, the cards and the closed
# folds.
CARDS_OTHER = 150
# A page or a message the session writes whole, outside its closed folds: an ask of
# `lem ask put --file`, a plan's summary.
WHOLE = 300

TAG = re.compile(
    r"<(?P<end>/?)(?P<name>details|summary)(?P<rest>(?:\s[^>]*)?)>", re.IGNORECASE
)
OPEN = re.compile(r"(?:^|\s)open(?:[\s=]|$)", re.IGNORECASE)
LETTER = re.compile(r"[^\W\d_]")
DETAILS = "details"

# How a line counts: text outside a code fence, a line of code, a line of a chart, or a line
# that draws as no text (a fence's mark, a chart's first line of words).
type Read = Literal["prose", "code", "chart", "none"]
PROSE: Read = "prose"
CODE: Read = "code"
CHART: Read = "chart"
NONE: Read = "none"


def plain(line: str) -> int:
    """The words of `line`, as `wc -w` counts them."""
    return len(line.split())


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


def taken(piece: str, found: re.Match[str] | None, folds: list[bool]) -> int:
    """The words of `piece`, the text of a line before the fold's tag `found` or after its last
    one, unless a closed fold holds it; then the tag taken into `folds`, which says for each fold
    open around the text whether it is closed: an opening tag adds its fold, closed when it has
    no `open`, and an end takes the last one off; a `<summary>` changes nothing."""
    words = 0 if any(folds) else plain(piece)
    if found is None or found["name"].lower() != DETAILS:
        return words
    if not found["end"]:
        folds.append(OPEN.search(found["rest"]) is None)
    elif folds:
        folds.pop()
    return words


def prose(line: str, folds: list[bool]) -> int:
    """The words of a `line` outside a code fence that stand outside each closed fold, the
    fold's tags left out; `folds` takes each tag of the line, in order."""
    words = 0
    start = 0
    for found in TAG.finditer(line):
        words += taken(line[start : found.start()], found, folds)
        start = found.end()
    return words + taken(line[start:], None, folds)


def line_words(line: str, read: Read, folds: list[bool]) -> int:
    """The words of `line`, which counts as `read`, with `folds` the folds open around it."""
    if read == PROSE:
        return prose(line, folds)
    if any(folds) or read == NONE:
        return 0
    return lettered(line) if read == CHART else plain(line)


def counted(text: str) -> int:
    """The words a person reads of `text`: a whitespace split outside each closed `<details>`
    fold, with a code fence's marks left out and a chart counted by the tokens of it that hold a
    letter, past its first line of words."""
    lines = text.splitlines()
    reads = fence_reads(lines)
    folds: list[bool] = []
    return sum(
        line_words(line, reads.get(index, PROSE), folds)
        for index, line in enumerate(lines)
    )
