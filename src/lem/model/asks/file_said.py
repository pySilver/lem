"""What one entry of the owner's notes on an attached file says, by its kind: the words of the
file it marks, and his words (`file_entries.py` reads the entries; the forms are Plannotator
0.29.18's, `renderAnnotationEntries` and `commentQuoteLine` of `packages/ui/utils/parser.ts` at the
tag `v0.29.18`).

A comment is `Feedback on: "WORDS"`, whose words may run over lines, then `> ` and his words,
whose later lines carry no `> `; a label is `[LABEL] Feedback on: "WORDS"` with its tip quoted
under it; a deletion is `Remove this`, the words in a fence, and `> I don't want this in the
document.`; a note on the whole file is `General feedback about the document`. Any other entry is
a fault that names it, never a note read wrong.
"""

import re

from lem.kernel.errors import Fault
from lem.model.asks.fenced_lines import fenced_at

COMMENT = 'Feedback on: "'
LABEL = re.compile(r'\[([^\]]+)\] Feedback on: "')
DELETION = "Remove this"
WHOLE = "General feedback about the document"
UNWANTED = "> I don't want this in the document."
FORM = '### N. (line L) Feedback on: "WORDS", then > and the note'
# A deletion's fence: the line that opens it and the line that closes it.
OPEN_AND_CLOSE = 2


def unread(line: str) -> Fault:
    """The fault of a line of the file's part that is in no form Lem reads."""
    return Fault(
        f"the owner's reply holds a note on an attached file in a form Lem does not read: "
        f"{line!r}; Plannotator 0.29.18 writes {FORM}"
    )


def said(rest: str, under: list[str], heading: str) -> tuple[str, str]:
    """The words an entry marks and the owner's words, by the entry's kind: `rest` is its
    heading after the number and the lines, `under` the lines under it."""
    label = LABEL.match(rest)
    if rest.startswith(COMMENT):
        return quoted(rest.removeprefix(COMMENT), under)
    if label is not None:
        words, tip = quoted(rest.removeprefix(label[0]), under)
        return words, f"[{label[1]}] {tip}".strip()
    if rest == DELETION:
        return deleted(under)
    if rest == WHOLE:
        return "", plain(under)
    raise unread(heading)


def quoted(start: str, under: list[str]) -> tuple[str, str]:
    """The words in quotes from `start` on, which may run over lines of `under`, and the
    owner's words after them."""
    parts = [start]
    rest = list(under)
    while not parts[-1].endswith('"') and rest:
        parts.append(rest.pop(0))
    if not parts[-1].endswith('"'):
        raise unread(start)
    return "\n".join(parts)[:-1], plain(rest)


def deleted(under: list[str]) -> tuple[str, str]:
    """The words a deletion marks, in its fence, and the words Lem keeps of it."""
    marks = fenced_at(under)
    if len(marks) < OPEN_AND_CLOSE or UNWANTED not in under:
        raise unread(DELETION)
    opened, closed = marks[:OPEN_AND_CLOSE]
    return "\n".join(under[opened + 1 : closed]), DELETION


def plain(lines: list[str]) -> str:
    """The owner's words: the lines with the `> ` of a quote taken off, as one text."""
    kept = (line.removeprefix("> ").removeprefix(">") for line in lines)
    return "\n".join(kept).strip()
