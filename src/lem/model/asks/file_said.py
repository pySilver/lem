"""What one entry of the owner's notes on an attached file says, by its kind: the words of the
file it marks, and his words (`file_entries.py` reads the entries; the forms are Plannotator
0.29.18's, `renderAnnotationEntries` and `commentQuoteLine` of `packages/ui/utils/parser.ts` at the
tag `v0.29.18`).

A comment is `Feedback on: "WORDS"`, whose words may run over lines, then `> ` and his words:
`commentQuoteLine` puts the `> ` before his first line only, so a `>` that starts a later line is
his own and stays. A label is `[LABEL] Feedback on: "WORDS"` with its tip quoted under it the same
way. The marked words end on the line that ends in a double quote right before his `> ` line, so
`He said "wait"` and the line after it read whole; when no `> ` line follows such a line (no words
of his, no tip), they end on the one line that ends in a double quote. A deletion is `Remove
this`, the words in a fence, and `> I don't want this in the document.`; a note on the whole file
is `General feedback about the document`. Any other entry, and a quote whose end two lines could
each be, is a fault that names it, never a note read wrong.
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
    lines = [start, *under]
    cut = quote_length(lines)
    if cut is None:
        raise unread(start)
    words = "\n".join(lines[:cut])
    return words[:-1], plain(lines[cut:])


def quote_length(lines: list[str]) -> int | None:
    """How many of `lines` the quote takes, when one line alone can end it."""
    ends = quote_ends(lines)
    return ends[0] if len(ends) == 1 else None


def quote_ends(lines: list[str]) -> list[int]:
    """How many of `lines` run up to each line that can end the quote: each that ends in a
    double quote with his first line, which Plannotator starts with `> `, right after it, or,
    with no such line, each that ends in a double quote."""
    numbered = list(enumerate(lines))
    closed = [at + 1 for at, line in numbered if line.endswith('"')]
    opened = {at for at, line in numbered if line.startswith(">")}
    return [at for at in closed if at in opened] or closed


def deleted(under: list[str]) -> tuple[str, str]:
    """The words a deletion marks, in its fence, and the words Lem keeps of it."""
    marks = fenced_at(under)
    if len(marks) < OPEN_AND_CLOSE or UNWANTED not in under:
        raise unread(DELETION)
    opened, closed = marks[:OPEN_AND_CLOSE]
    return "\n".join(under[opened + 1 : closed]), DELETION


def plain(lines: list[str]) -> str:
    """The owner's words: the lines with the `> ` that Plannotator puts before the first line
    taken off, as one text; a `>` that starts a later line is his."""
    if not lines:
        return ""
    first = lines[0].removeprefix("> ").removeprefix(">")
    return "\n".join([first, *lines[1:]]).strip()
