"""Each chart of a `<details>` fold taken out to the top level of a message, before its first fold
(criterion 11 of `docs/plans/2026-12-07-explainer-at-each-approval.md`): the owner's Inbox draws a
fence that draws (`kind.DRAWN`, a ```` ```mermaid ```` block) only at the top level, and shows one
inside a fold as raw text (his read of safety stop 20 of flaky-checks-fixed-not-rerun, 2026-12-07:
"in plannotator inbox I see raw flowchart").

Every line stays: a chart leaves its fold whole, with its fence's indent taken off, and goes before
the line that opens the first fold of the text (`fold_depths.py`), in the order the folds held
them; the fold keeps the rest of its part. A fence that never closes stays where it is: taken out,
it would take the rest of the text with it. A text with no chart in a fold comes back as it is.
"""

from lem.model.asks import kind
from lem.model.asks.fold_depths import depths, first_fold, rows_of
from lem.model.criteria import fences

type Charts = tuple[fences.Fence, ...]


def charts_in(lines: list[str]) -> tuple[Charts, int | None]:
    """The fences of `lines` that draw, stand in a fold and close, and the line that opens the
    first fold (None with no fold)."""
    found = fences.fences(lines)
    open_at = depths(lines, found)
    drawn = (fence for fence in found if fence.word in kind.DRAWN)
    inside = (fence for fence in drawn if open_at[fence.first])
    closed = (fence for fence in inside if fences.closes(fence, lines[fence.last]))
    return tuple(closed), first_fold(open_at)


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


def kept(lines: list[str], charts: Charts, first: int) -> list[str]:
    """The lines of `lines` from the line `first` on, with no line a chart of `charts` leaves."""
    taken = {row for chart in charts for row in spent(lines, chart)}
    numbered = enumerate(lines[first:], first)
    return [line for row, line in numbered if row not in taken]


def head_of(lines: list[str], first: int) -> list[str]:
    """The lines of `lines` before the line `first`, and a blank line after them when the last
    holds text, so that a chart after them opens a block of its own."""
    head = lines[:first]
    gap = head and head[-1].strip()
    return [*head, ""] if gap else head


def shown_of(lines: list[str], charts: Charts) -> list[str]:
    """The lines of each chart of `charts`, in their order, as they stand out of their folds."""
    return [row for chart in charts for row in moved(lines, chart)]


def lifted(text: str) -> str:
    """`text` with each chart of a fold before its first fold, at the top level, and every
    other line as it was."""
    lines = text.split("\n")
    charts, first = charts_in(lines)
    if not charts or first is None:
        return text
    shown = (*head_of(lines, first), *shown_of(lines, charts))
    return "\n".join((*shown, *kept(lines, charts, first)))
