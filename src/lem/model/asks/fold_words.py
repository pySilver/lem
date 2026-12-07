"""The words of one line of prose that a person reads, outside each closed `<details>` fold, and
the folds the line opens and closes (`words_read.py`, which counts a whole text with them).

A fold's tags, `<details>` and `<summary>` with their ends, are no words; a tag in inline code is
text the page shows, and opens or closes no fold.
"""

import re

TAG = re.compile(
    r"<(?P<end>/?)(?P<name>details|summary)(?P<rest>(?:\s[^>]*)?)>", re.IGNORECASE
)
# An inline code span: a run of backticks, its text, and a run of the same length.
CODE_SPAN = re.compile(r"(`+).+?\1")
OPEN = re.compile(r"(?:^|\s)open(?:[\s=]|$)", re.IGNORECASE)
DETAILS = "details"


def plain(line: str) -> int:
    """The words of `line`, as `wc -w` counts them."""
    return len(line.split())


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


def tags_of(line: str) -> tuple[re.Match[str], ...]:
    """The fold's tags of `line`, outside its inline code spans."""
    spans = [found.span() for found in CODE_SPAN.finditer(line)]
    return tuple(
        found
        for found in TAG.finditer(line)
        if not any(start <= found.start() < end for start, end in spans)
    )


def prose(line: str, folds: list[bool]) -> int:
    """The words of a `line` outside a code fence that stand outside each closed fold, the
    fold's tags left out; `folds` takes each tag of the line, in order."""
    words = 0
    start = 0
    for found in tags_of(line):
        words += taken(line[start : found.start()], found, folds)
        start = found.end()
    return words + taken(line[start:], None, folds)
