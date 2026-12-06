"""A change of the criteria from the owner's note as the criteria's ask shows it (the owner's ruling
of 2026-12-02, "The second question shows him the final words and what his pick costs"; the plan
talk of `decision-pages-put-the-decision-first`, question 11): each pair of
`lem criteria change SLUG --pairs` in place in the criteria, a changed criterion with
" (changed)" and the line "Before: TEXT" under it, a removed one as its text before with
" (removed)", an added one with " (added)", and the load before under the load when the change
moved it (`criteria_marks.py`). Only while the criteria wait for his yes to the text the change
wrote. A persona's rewrite that binds the text is marked the same way, with "Original: TEXT" in
the place of "Before: TEXT" (`rewrite_marks.py`).
"""

from typing import TYPE_CHECKING

from lem.model.asks import rewrite_marks
from lem.model.asks.marks_edits import Mark, Marks, Removed
from lem.model.criteria import note, waits
from lem.model.criteria.read import sheet_of

if TYPE_CHECKING:
    from lem.records.criteria import Pair
    from lem.records.criterion import Criterion
    from lem.records.task import Task

# The steps of a case before the change stand quoted under its sentence before.
STEP = "> "


def before_of(criterion: Criterion) -> tuple[str, ...]:
    """The lines of a criterion before the change: its sentence, then each step of its case,
    quoted."""
    steps = (f"{STEP}{step}" for step in criterion.case)
    return (f"Before: {criterion.text}", *steps)


def mark_of(pair: Pair) -> Mark | None:
    """The mark of a changed or an added criterion, or None for a removed one."""
    if pair.after is None:
        return None
    if pair.before is None:
        return Mark(number=pair.after.number, said="added")
    return Mark(number=pair.after.number, said="changed", under=before_of(pair.before))


def marks_of(task: Task, text: str) -> Marks:
    """The marks of the criteria `text`: each persona's rewrite that binds them
    (`rewrite_marks.py`), and the change from his note while they wait for his yes after it."""
    rewritten = rewrite_marks.marks_of(task, sheet_of(text, note.NAME).criteria)
    return rewrite_marks.with_rewrites(change_marks(task, text), rewritten)


def change_marks(task: Task, text: str) -> Marks:
    """The marks of the change from his note while the criteria `text` wait for his yes after
    it; no mark for any other wait."""
    hold = waits.hold_of(task)
    changed = hold is not None and hold.line == waits.CHANGED
    if not changed or task.criteria.change is None:
        return Marks()
    shown = note.shown_of(task, note.NAME, text, again=False)
    marks = tuple(filter(None, map(mark_of, shown.pairs)))
    removed = tuple(
        Removed(number=pair.before.number, text=pair.before.text)
        for pair in shown.pairs
        if pair.after is None and pair.before is not None
    )
    return Marks(
        marks=marks,
        removed=removed,
        moved=shown.load_before != shown.load_after,
        load_before=shown.load_before,
    )
