"""Where the marks of a change go in a text of criteria (`criteria_marks.py`): the last line of a
criterion's sentence, the numbered line of each criterion, the last line of words of a span, and
the end of the load part. A line inside a code block is never a criterion's.
"""

import re
from typing import TYPE_CHECKING

from lem.model.criteria import load_text, section
from lem.model.criteria.lines import NO_TEST, STEP, TEST

if TYPE_CHECKING:
    from lem.model.criteria.layout import Layout

NUMBERED = re.compile(r"^(?P<number>\d+)\.\s+\S")
NO_LOAD = "Before: no load part."
# The starts of a line that ends a criterion's sentence: a list line, a heading, a fence.
ENDS = ("- ", "#", "```", "~~~")


def ends_sentence(row: str, *, code: bool) -> bool:
    """Whether `row` ends a criterion's sentence: a blank line, a line of code, another
    criterion, a step of its case, a test, a list line, a heading or a fence."""
    said = row.strip()
    if code or not said or said.startswith(ENDS):
        return True
    shapes = (NUMBERED, STEP, TEST, NO_TEST)
    return any(shape.match(row) for shape in shapes)


def sentence_end(rows: list[str], layout: Layout, start: int) -> int:
    """The index of the last line of the sentence of the criterion that opens at `start`."""
    end = start
    for index in range(start + 1, layout.bounds.stop):
        if ends_sentence(rows[index], code=index in layout.code):
            break
        end = index
    return end


def opened(rows: list[str], layout: Layout) -> dict[int, int]:
    """The index of each criterion's numbered line in the section, by its number."""
    found: dict[int, int] = {}
    for index in layout.bounds:
        numbered = NUMBERED.match(rows[index])
        if numbered and index not in layout.code:
            found[int(numbered["number"])] = index
    return found


def last_words(rows: list[str], start: int, stop: int) -> int:
    """The index of the last line that is not blank in `start` to `stop`, `start` at least."""
    last = stop - 1
    while last > start and not rows[last].strip():
        last -= 1
    return last


def load_end(rows: list[str], layout: Layout) -> int | None:
    """The index of the load part's last line that is not blank, or None with no part."""
    lines = tuple(rows)
    start = section.heading(lines, layout.code, load_text.HEADING)
    if start < 0:
        return None
    stop = section.ending(lines, layout.code, start, section.NEXT_PART)
    return last_words(rows, start, stop)


def load_lines(text: str | None) -> list[str]:
    """The load before, as quoted lines under "Before:", or the line that there was none."""
    said = (text or "").strip()
    if not said:
        return [NO_LOAD]
    quoted = [f"> {line}".rstrip() for line in said.split("\n")]
    return ["Before:", "", *quoted]
