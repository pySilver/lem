"""A change of the criteria from the owner's note as the criteria's ask says it above the
criteria (the owner's ruling of 2026-12-02, "The second question shows him the final words and
what his pick costs"): each pair of `lem criteria change SLUG --pairs`, a changed criterion's text
before beside its text after with its number before and after, a removed one with its text
before, an added one with its text after; and the load before beside the load after when the
change moved it. Only while the criteria wait for his yes to the text the change wrote.
"""

from typing import TYPE_CHECKING

from lem.model.asks.criteria_said import quoted
from lem.model.criteria import note, waits

if TYPE_CHECKING:
    from lem.records.criteria import Pair
    from lem.records.criterion import Criterion
    from lem.records.task import Task

HEADING = "## What the owner's note changed"
STEP = "    - "


def side_of(label: str, criterion: Criterion) -> list[str]:
    """One side of a pair: its label with the criterion's number and its sentence, then each
    step of its case."""
    head = f"  - {label}, criterion {criterion.number}: {criterion.text}"
    return [head, *(f"{STEP}{step}" for step in criterion.case)]


def pair_of(pair: Pair) -> list[str]:
    """The lines of one pair: changed with both sides, removed with its side before, added
    with its side after."""
    said = pair.change.capitalize()
    lines = [f"- {said}:"]
    if pair.before is not None:
        lines.extend(side_of("Before", pair.before))
    if pair.after is not None:
        lines.extend(side_of("After", pair.after))
    return lines


def loads_of(shown: note.Shown) -> list[str]:
    """The load before beside the load after, when the change moved it; nothing otherwise."""
    if shown.load_before == shown.load_after:
        return []
    before = quoted(shown.load_before or "No load part.")
    after = quoted(shown.load_after or "No load part.")
    return ["The load before:", "", before, "", "The load now:", "", after]


def change_of(task: Task, text: str) -> str | None:
    """The change from his note while the criteria `text` wait for his yes after it: the pairs
    and the loads, under their heading; None for any other wait."""
    hold = waits.hold_of(task)
    changed = hold is not None and hold.line == waits.CHANGED
    if not changed or task.criteria.change is None:
        return None
    shown = note.shown_of(task, note.NAME, text, again=False)
    lines = [HEADING, ""]
    for pair in shown.pairs:
        lines.extend(pair_of(pair))
    if shown.pairs:
        lines.append("")
    lines.extend(loads_of(shown))
    return "\n".join(lines).rstrip("\n")
