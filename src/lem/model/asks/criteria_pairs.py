"""A change of the criteria from the owner's note as the criteria's ask shows it (the owner's ruling
of 2026-12-02, "The second question shows him the final words and what his pick costs"; the plan
talk of `decision-pages-put-the-decision-first`, question 11): each pair of
`lem criteria change SLUG --pairs` in place in the criteria, a changed criterion with
" (changed)" and the line "Before: TEXT" under it, a removed one as its text before with
" (removed)", an added one with " (added)", and the load before under the load when the change
moved it (`criteria_marks.py`). A heading of a part that the change moved, as an order of parts
in his words that became a heading's mark `(after SLUG)`, marks the first criterion under it with
" (heading changed)", or adds to its mark, and the line "Heading before: HEADING" under it
(`docs/plans/2026-12-12-split-names-what-each-part-needs.md`, criterion 8). Only while the
criteria wait for his yes to the text the change wrote. A persona's rewrite that binds the text
is marked the same way, with "Original: TEXT" in the place of "Before: TEXT"
(`rewrite_marks.py`).
"""

from operator import attrgetter
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import rewrite_marks
from lem.model.asks.marks_edits import Mark, Marks, Removed
from lem.model.criteria import change, note, waits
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


def firsts_of(criteria: tuple[Criterion, ...]) -> dict[str, int]:
    """The number of the first criterion under each heading, by the heading."""
    firsts: dict[str, int] = {}
    for criterion in criteria:
        if criterion.part is not None:
            firsts.setdefault(criterion.part, criterion.number)
    return firsts


def heading_mark(number: int, before: str) -> Mark:
    """The mark of a heading that moved, on criterion `number`, with the heading before it."""
    return Mark(
        number=number, said="heading changed", under=(f"Heading before: {before}",)
    )


def heading_marks(shown: note.Shown) -> tuple[Mark, ...]:
    """The mark of each heading the change moved, on the first criterion under it after the
    change, with the heading before it; a heading no criterion is under any more marks none."""
    firsts = firsts_of(shown.after)
    found: list[Mark] = []
    for before, after in change.headings(shown.before, shown.after):
        number = firsts.get(after)
        if number is not None:
            found.append(heading_mark(number, before))
    return tuple(found)


def merged(kept: Mark | None, mark: Mark) -> Mark:
    """The mark of a heading, or the mark of a pair on the same criterion with the
    heading's line under it too."""
    if kept is None:
        return mark
    return replace(kept, under=(*kept.under, *mark.under))


def pair_marks(shown: note.Shown) -> tuple[Mark, ...]:
    """The mark of each changed or added criterion and of each heading the change moved, in
    the order of their numbers: a criterion that both mark keeps its pair's mark, with the
    heading's line under it too (`merged`)."""
    paired = filter(None, map(mark_of, shown.pairs))
    found = {mark.number: mark for mark in paired}
    for mark in heading_marks(shown):
        found[mark.number] = merged(found.get(mark.number), mark)
    return tuple(sorted(found.values(), key=attrgetter("number")))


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
    marks = pair_marks(shown)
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
