"""The criteria of the criteria's ask with each change marked in place (criterion 5 of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`, and its plan talk, question 11):
a changed criterion keeps its text with " (changed)" after its sentence and its text before on a
line under it; an added one gets " (added)"; a removed one stands as its text before with
" (removed)", as a paragraph of its own where its number stood; a changed load keeps its load
before under it. The owner reads the change where it is, in the one list he approves, and no part
above the criteria repeats it.

Only the lines of the criteria's section and of the load part change: every other line stays as
it is, in the same order (`marks_edits.py`, `marks_lines.py`).
"""

from lem.model.asks import marks_lines
from lem.model.asks.marks_edits import Edits, Marks, marked_criteria
from lem.model.criteria.layout import layout_of

NAME = "criteria.md"
REMOVED_LOAD = "## The load (removed)"


def edits_of(rows: list[str], marks: Marks) -> tuple[Edits, bool]:
    """Where each mark of `marks` goes in `rows`, and whether the text has a load part."""
    layout = layout_of("\n".join(rows), NAME)
    edits = Edits()
    marked_criteria(rows, layout, marks, edits)
    end = marks_lines.load_end(rows, layout)
    if marks.moved and end is not None:
        lines = marks_lines.load_lines(marks.load_before)
        edits.under.setdefault(end, []).extend(lines)
    return edits, end is not None


def written(rows: list[str], edits: Edits) -> list[str]:
    """`rows` with `edits`: each paragraph with a blank line before it and after it."""
    out: list[str] = []
    for index, row in enumerate(rows):
        before = edits.before.get(index)
        if before:
            out.extend(("", *before, ""))
        out.append(row + edits.after_line.get(index, ""))
        following = rows[index + 1 : index + 2]
        out.extend(paragraph(edits.under.get(index), following))
    return out


def paragraph(lines: list[str] | None, rest: list[str]) -> list[str]:
    """`lines` as a paragraph under a line: a blank line before them, and one after them when
    the next line, the one of `rest`, has words; nothing with no lines."""
    if not lines:
        return []
    after = [""] if rest and rest[0].strip() else []
    return ["", *lines, *after]


def marked(text: str, marks: Marks) -> str:
    """`text`, a text of criteria, with each mark of `marks` in place."""
    if not marks.any():
        return text
    rows = text.split("\n")
    edits, has_load = edits_of(rows, marks)
    out = written(rows, edits)
    if marks.moved and not has_load:
        said = marks_lines.load_lines(marks.load_before)[2:]
        out.extend(("", REMOVED_LOAD, "", *said))
    return "\n".join(out)
