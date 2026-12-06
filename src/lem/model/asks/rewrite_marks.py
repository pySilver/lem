"""A persona's rewrite as the criteria page shows it (criterion 5 of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`; the owner's ruling of
2026-12-06, "The rewrite, with the original one line under it, marked as changed"): the
criterion's sentence now, with " (changed)" after it and the line "Original: TEXT" under it, the
sentence the personas read. Only a rewrite that binds the text (`model/criteria/rewrites.py`):
after his own change of the criteria, his change is what the page marks.

A criterion that his change marks too keeps one mark, with both lines under it.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks.marks_edits import Mark
from lem.model.criteria import digest, rewrites

if TYPE_CHECKING:
    from lem.model.asks.marks_edits import Marks
    from lem.records.criterion import Criterion
    from lem.records.task import Task

ORIGINAL = "Original: {0}"


def marks_of(task: Task, criteria: tuple[Criterion, ...]) -> tuple[Mark, ...]:
    """The mark of each criterion of `criteria` that says a binding rewrite's sentence, with
    the sentence the personas read under it."""
    before = rewrites.undone(criteria, rewrites.binding(task))
    return tuple(
        Mark(number=now.number, said="changed", under=(ORIGINAL.format(was.text),))
        for now, was in zip(criteria, before, strict=True)
        if not digest.same(now.text, was.text)
    )


def joined(his: Mark | None, rewritten: Mark) -> Mark:
    """The mark of a criterion that a rewrite marks: his mark with the rewrite's line under
    it, or the rewrite's alone."""
    if his is None:
        return rewritten
    return replace(his, under=(*his.under, *rewritten.under))


def with_rewrites(marks: Marks, rewritten: tuple[Mark, ...]) -> Marks:
    """`marks` of his change with the marks of the rewrites; a criterion both mark keeps his
    mark, with the rewrite's line under it too."""
    if not rewritten:
        return marks
    his = {mark.number: mark for mark in marks.marks}
    for mark in rewritten:
        his[mark.number] = joined(his.get(mark.number), mark)
    ordered = tuple(his[number] for number in sorted(his))
    return replace(marks, marks=ordered)
