"""The named parts of a task's markdown files that `learned.md` takes (`learned.py`): the
sections under the `## ` headings, the items of a list at the left margin, the first sentence of
a paragraph, and the numbered criteria of a draft `criteria.md`.

A heading inside a code block is code, never a part (`model/criteria/fences.py`). The reads are
lenient: a file that is not in its usual form gives fewer lines, never a refusal, since the start
again that writes `learned.md` does not wait for the form of a note.
"""

import re
from itertools import pairwise

from lem.model.criteria import fences
from lem.model.criteria.layout import code_of
from lem.model.task import quotes
from lem.records.base import Frozen

# A heading: its marks and its title, with a closing run of marks left out.
HEADING = re.compile(r"^(#{1,6})[ \t]+(.*?)[ \t]*#*[ \t]*$")
# A heading of a section or above.
TOP = re.compile(r"^#{1,2}[ \t]")
# A row of a list at the left margin: a number or a bullet, and its text.
LISTED = re.compile(r"^(?:\d+\.|[-*+])[ \t]+(.*)$")
# The bold run a row of a list opens with: an option's label.
LABEL = re.compile(r"\*\*([^*]+?)\*\*")
# A numbered row at the left margin: a criterion of a draft.
NUMBERED = re.compile(r"^\d+\.[ \t]")
SECTION = 2
# The rows of a text, or the lines a read gives.
type Rows = tuple[str, ...]
# What ends a paragraph: a row with no text.
PARAGRAPHS = re.compile(r"\n[ \t]*\n")
CRITERIA = "Acceptance criteria"
NONE = frozenset(("", "none"))


class Section(Frozen, frozen=True, kw_only=True):
    """One part of a text under a `## ` heading: its title, and its rows up to the next
    heading of that level or above, each row of a code block left blank."""

    title: str
    rows: Rows


def plain_of(text: str) -> list[str]:
    """The rows of `text`, each row of a code block, its fences too, left blank."""
    rows = text.splitlines()
    code = code_of(fences.fences(rows))
    return ["" if index in code else row for index, row in enumerate(rows)]


def tops_of(plain: list[str]) -> tuple[int, ...]:
    """The numbers of the rows that are a heading of a section or above."""
    marks = map(TOP.match, plain)
    return tuple(index for index, mark in enumerate(marks) if mark)


def section_at(plain: list[str], bound: tuple[int, int]) -> Section | None:
    """The section whose heading is the first row of `bound`, up to its second; None when
    that row heads no section of its level."""
    start, end = bound
    found = HEADING.match(plain[start])
    if found is None or len(found[1]) != SECTION:
        return None
    rows = tuple(plain[start + 1 : end])
    return Section(title=found[2], rows=rows)


def sections_of(text: str) -> tuple[Section, ...]:
    """Every `## ` section of `text`, in its order."""
    plain = plain_of(text)
    ends = (*tops_of(plain), len(plain))
    found = (section_at(plain, bound) for bound in pairwise(ends))
    return tuple(filter(None, found))


def section_of(text: str, title: str) -> Rows:
    """The rows of the first `## TITLE` section of `text`, its case aside; none when it has
    none."""
    wanted = title.casefold()
    found = (one for one in sections_of(text) if one.title.casefold() == wanted)
    return next((one.rows for one in found), ())


def unbolded(text: str) -> str:
    """A text on one line, with the marks of its bold runs left out."""
    flat = " ".join(text.split())
    return quotes.BOLD_RUN.sub(quotes.unbolded, flat)


def wrapped(rows: Rows, form: re.Pattern[str]) -> Rows:
    """Each row of `form` at the left margin, on one line with the rows that wrap it, and
    none of the rows of a list under it."""
    runs: list[list[str]] = []
    run: list[str] = []
    for row in rows:
        if form.match(row):
            run = [row]
            runs.append(run)
        elif quotes.goes_on(row):
            run.append(row)
        else:
            run = []
    words = (" ".join(one).split() for one in runs)
    return tuple(map(" ".join, words))


def listed_of(rows: Rows) -> Rows:
    """The text of each row of a list at the left margin of the rows, without its number or
    its bullet, on one line with the rows that wrap it, its bold runs as written."""
    return tuple(LISTED.sub(r"\1", entry) for entry in wrapped(rows, LISTED))


def ended(sentence: str) -> str:
    """A sentence with its end mark: a full stop when it has none."""
    return sentence if sentence.endswith((".", "!", "?")) else f"{sentence}."


def first_sentences(rows: Rows) -> Rows:
    """The first sentence of each row of a list at the left margin of the rows, with its end
    mark, a bare "none" left out."""
    said = [quotes.first_sentence(unbolded(entry)) for entry in listed_of(rows)]
    kept = (one for one in said if one.casefold() not in NONE)
    return tuple(map(ended, kept))


def label_of(entry: str) -> str:
    """The label of a row of a list: the bold run it opens with, or else its first
    sentence."""
    bold = LABEL.match(entry)
    return bold[1] if bold else quotes.first_sentence(unbolded(entry))


def labels_of(rows: Rows) -> Rows:
    """The label of each row of a list at the left margin of the rows, with its end mark:
    an option `**A: Delete the test** leads to ...` gives `A: Delete the test.`."""
    said = (label_of(entry) for entry in listed_of(rows))
    return tuple(ended(one) for one in said if one)


def opening_of(rows: Rows) -> str | None:
    """The first sentence of the first paragraph of the rows, with its end mark, or None for
    rows of no text."""
    joined = "\n".join(rows).strip()
    paragraph = PARAGRAPHS.split(joined, maxsplit=1)[0]
    said = quotes.first_sentence(unbolded(paragraph))
    return ended(said) if said else None


def draft_of(text: str) -> Rows:
    """Each criterion of the `## Acceptance criteria` section of a `criteria.md`, its number
    and its sentence on one line, with none of the steps of its case."""
    rows = section_of(text, CRITERIA)
    return tuple(map(unbolded, wrapped(rows, NUMBERED)))
