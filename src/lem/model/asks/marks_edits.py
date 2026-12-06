"""The marks of a change of the criteria, and where each criterion's mark goes in their text
(`criteria_marks.py`): a word after the last line of its sentence and its lines under it, and a
removed criterion where its number stood or after the last criterion.
"""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from lem.model.asks import marks_lines
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.model.criteria.layout import Layout


class Mark(Frozen, frozen=True, kw_only=True):
    """One criterion's mark: its number, the word after its sentence (`changed`, `added`), and
    the lines under it, such as its text before."""

    number: int
    said: str
    under: tuple[str, ...] = ()


class Removed(Frozen, frozen=True, kw_only=True):
    """A criterion the change removed: its number and its text before."""

    number: int
    text: str


class Marks(Frozen, frozen=True, kw_only=True):
    """The marks of a text of criteria: each criterion's, each removed one, and the load before
    the change when the change moved it (`moved`; None for a text with no load before)."""

    marks: tuple[Mark, ...] = ()
    removed: tuple[Removed, ...] = ()
    moved: bool = False
    load_before: str | None = None

    def any(self) -> bool:
        """Whether there is a mark at all."""
        return bool(self.marks or self.removed or self.moved)


@dataclass(kw_only=True, slots=True)
class Edits:
    """Where the marks go in a text's lines, each by the index of its line: a word after the
    line, a paragraph after it, and a paragraph before it."""

    after_line: dict[int, str] = field(default_factory=dict)
    under: dict[int, list[str]] = field(default_factory=dict)
    before: dict[int, list[str]] = field(default_factory=dict)


def mark_at(
    rows: list[str], layout: Layout, start: int, mark: Mark, edits: Edits
) -> None:
    """Put `mark` into `edits` for the criterion whose numbered line is `start`: its word after
    the sentence, its lines under it at the indent of the criterion's text."""
    end = marks_lines.sentence_end(rows, layout, start)
    edits.after_line[end] = f" ({mark.said})"
    numbered = marks_lines.NUMBERED.match(rows[start])
    indent = " " * (numbered.end() - 1) if numbered else "   "
    lines = [f"{indent}{line}".rstrip() for line in mark.under]
    if lines:
        edits.under.setdefault(end, []).extend(lines)


def marked_criteria(
    rows: list[str], layout: Layout, marks: Marks, edits: Edits
) -> None:
    """Put each criterion's mark of `marks`, and each removed one, into `edits`."""
    starts = marks_lines.opened(rows, layout)
    for mark in marks.marks:
        start = starts.get(mark.number)
        if start is not None:
            mark_at(rows, layout, start, mark, edits)
    last = marks_lines.last_words(rows, layout.bounds.start, layout.bounds.stop)
    for removed in marks.removed:
        removed_at(removed, starts.get(removed.number), last, edits)


def removed_at(removed: Removed, start: int | None, last: int, edits: Edits) -> None:
    """Put a removed criterion into `edits`: before the numbered line `start` that now has its
    number, or with no such line after the line `last`, the section's last of words."""
    said = f"Before, criterion {removed.number}: {removed.text} (removed)"
    if start is None:
        edits.under.setdefault(last, []).append(said)
    else:
        edits.before.setdefault(start, []).append(said)
