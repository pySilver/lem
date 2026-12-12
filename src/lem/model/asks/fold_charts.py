"""Each chart of a `<details>` fold taken out to the top level of a message, before the outermost
fold that holds it (criterion 11 of `docs/plans/2026-12-07-explainer-at-each-approval.md`): the
owner's Inbox draws a fence that draws (`kind.DRAWN`, a ```` ```mermaid ```` block) only at the
top level, and shows one inside a fold as raw text (his read of safety stop 20 of
flaky-checks-fixed-not-rerun, 2026-12-07: "in plannotator inbox I see raw flowchart").

Each chart goes before its own fold, not before the first fold of the message (criterion 7 of
`docs/plans/2026-12-09-second-look-opens-with-what-changed.md`): on a page of two questions, the
chart of the second question's fold stands under the second question, never under the first.

Every line stays: a chart leaves its fold whole, with its fence's indent taken off, and goes before
the line that opens the outermost fold around it (`fold_depths.py`); the charts of one fold keep
their order, and the fold keeps the rest of its part. A fence that never closes stays where it is:
taken out, it would take the rest of the text with it. A text with no chart in a fold comes back
as it is.
"""

from typing import TYPE_CHECKING

from lem.model.asks import kind
from lem.model.asks.fold_depths import depths, outermost, rows_of
from lem.model.criteria import fences

if TYPE_CHECKING:
    from collections.abc import Iterable

type Charts = tuple[fences.Fence, ...]
# The charts of the folds of a message, by the line that opens the outermost fold around each.
type Placed = dict[int, Charts]


def placed_of(open_at: list[int], charts: Iterable[fences.Fence]) -> Placed:
    """Each chart of `charts`, in its order, under the line that opens the outermost fold
    around it, of the depths `open_at` of each line."""
    placed: Placed = {}
    for chart in charts:
        row = outermost(open_at, chart.first)
        placed[row] = (*placed.get(row, ()), chart)
    return placed


def charts_in(lines: list[str]) -> Placed:
    """The fences of `lines` that draw, stand in a fold and close, by the line that opens the
    outermost fold around each."""
    found = fences.fences(lines)
    open_at = depths(lines, found)
    drawn = (fence for fence in found if fence.word in kind.DRAWN)
    inside = (fence for fence in drawn if open_at[fence.first])
    closed = (fence for fence in inside if fences.closes(fence, lines[fence.last]))
    return placed_of(open_at, closed)


def moved(lines: list[str], chart: fences.Fence) -> list[str]:
    """The lines of `chart`, its fence's indent taken off, then a blank line."""
    indent = " " * chart.indent
    rows = (lines[row] for row in rows_of(chart))
    return [*(row.removeprefix(indent) for row in rows), ""]


def spent(lines: list[str], chart: fences.Fence) -> range:
    """The lines `chart` leaves: its own, and the blank line after it when a blank line stands
    before it too, so that no gap of two blank lines stays in the fold."""
    before = lines[chart.first - 1] if chart.first else ""
    after = lines[chart.last + 1 : chart.last + 2]
    both = not before.strip() and after == [""]
    return range(chart.first, chart.last + 1 + int(both))


def shown_of(lines: list[str], charts: Charts, before: list[str]) -> list[str]:
    """The lines of each chart of `charts`, in their order, as they stand out of their folds,
    after a blank line when the last line of `before` holds text, so that they open a block of
    their own; no line with no chart."""
    if not charts:
        return []
    gap = [""] if before and before[-1].strip() else []
    return [*gap, *(row for chart in charts for row in moved(lines, chart))]


def rebuilt(lines: list[str], placed: Placed) -> list[str]:
    """`lines` with the charts of `placed` before the line that opens the outermost fold around
    each, and with no line those charts leave."""
    charts = (chart for held in placed.values() for chart in held)
    taken = {index for chart in charts for index in spent(lines, chart)}
    shown: list[str] = []
    for row, line in enumerate(lines):
        shown.extend(shown_of(lines, placed.get(row, ()), shown))
        if row not in taken:
            shown.append(line)
    return shown


def lifted(text: str) -> str:
    """`text` with each chart of a fold before the outermost fold that holds it, at the top
    level, and every other line as it was."""
    lines = text.split("\n")
    placed = charts_in(lines)
    if not placed:
        return text
    return "\n".join(rebuilt(lines, placed))
