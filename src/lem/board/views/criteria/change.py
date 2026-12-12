"""The change of the criteria from the owner's note, above the whole criteria that wait for his
yes again (`board_task.change_block` and `board_model.change_of` on `main`): his note, and each
changed criterion's text before beside its new text, a removed one with its text before and an
added one with its new text; each heading of a part that moved, before and after
(`model/criteria/change.py` `headings`), from the text he answered and the one that waits; when
only the load changed, the load before it."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.board.inputs.task.criteria import Change, Pair, Side
from lem.kernel.errors import Refusal
from lem.model.criteria import note, waits
from lem.model.criteria.change import headings
from lem.model.criteria.layout import load_in
from lem.model.criteria.read import sheet_of

if TYPE_CHECKING:
    from lem.records.criteria import Change as Changed
    from lem.records.criteria import Pair as Paired
    from lem.records.criterion import Criterion
    from lem.records.task import Task

EACH = (
    " Each changed criterion shows its text before beside its new text; the whole criteria "
    "follow."
)
LOAD_ONLY = (
    " No criterion changed, only the load: it was “{0}”. The whole criteria follow, with the "
    "new load."
)
HEADING = " The heading “{0}” is now “{1}”."
HEADINGS_ONLY = (
    " No criterion changed, only the headings. The whole criteria follow, under the new "
    "headings."
)
LOAD_AND_HEADINGS = (
    " No criterion changed, only the headings and the load: it was “{0}”. The whole "
    "criteria follow, under the new headings, with the new load."
)
# The sides of each kind of pair, as their labels say them.
SIDES = MappingProxyType(
    {
        "changed": (("before", "Before"), ("after", "Now")),
        "removed": (("before", "Removed"),),
        "added": (("after", "Added"),),
    }
)


def side_of(label: str, criterion: Criterion) -> Side:
    """One side of a pair: its label with the criterion's number, its sentence, its steps."""
    named = f"{label} · criterion {criterion.number}"
    return Side(label=named, text=criterion.text, steps=criterion.case)


def pair_of(paired: Paired) -> Pair:
    """A criterion changed, removed or added, with its sides."""
    sides = sides_of(paired)
    return Pair(change=paired.change, sides=tuple(sides))


def sides_of(paired: Paired) -> list[Side]:
    """Each side of a pair, before first."""
    shown = {"before": paired.before, "after": paired.after}
    sides: list[Side] = []
    for key, label in SIDES[paired.change]:
        one = shown[key]
        if one is not None:
            sides.append(side_of(label, one))
    return sides


def change_of(task: Task, text: str) -> Change | None:
    """The change from his note while the criteria `text` wait for his yes again after it, or
    None."""
    hold = waits.hold_of(task)
    change = task.criteria.change
    if hold is None or hold.line != waits.CHANGED or change is None:
        return None
    words = f" “{change.words}”" if change.words else ""
    said = f"Lem changed them from your note{words}.{tail_of(change, text)}"
    return Change(said=said, pairs=tuple(map(pair_of, change.pairs)))


def criteria_in(text: str) -> tuple[Criterion, ...] | None:
    """The criteria of `text`, or None when it holds none the rules read: the card shows any
    file the task's session wrote, whole, below the line of the headings."""
    try:
        sheet = sheet_of(text, note.NAME)
    except Refusal:
        return None
    return sheet.criteria


def moved_of(change: Changed, text: str) -> str:
    """The line of each heading the change moved, from the text he answered to `text`; none
    when either text holds no criteria the rules read."""
    before, after = criteria_in(change.text), criteria_in(text)
    if before is None or after is None:
        return ""
    lines = (HEADING.format(*pair) for pair in headings(before, after))
    return "".join(lines)


def tail_of(change: Changed, text: str) -> str:
    """What follows his note: the headings that moved, then the pairs; with no pair, the load
    before it when the load changed, and that only the headings changed when it did not."""
    moved = moved_of(change, text)
    if change.pairs:
        return f"{moved}{EACH}"
    load = load_in(change.text)
    if load == load_in(text):
        return f"{moved}{HEADINGS_ONLY}"
    if moved:
        return f"{moved}{LOAD_AND_HEADINGS.format(load or 'none')}"
    return LOAD_ONLY.format(load or "none")
