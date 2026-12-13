"""The card Explainers on a task's Overview
(`docs/plans/2026-12-13-one-current-explainer-on-the-panel.md`, criteria 1 to 4): the one page that
matters now, and every other page of the task in a closed fold "Earlier pages", newest first by
the time each was made (`explainers.placed_of`).

The page it shows, in this order:

1. While a decision waits for the owner, the newest page of one that waits and names a page that
   is on disk: an ask that waits (its row says "changed criterion" for an ask about a criterion's
   change), the breaker that holds the task, his hold of a plan to read, and a merge the merge
   agent calls him for, whose page is that of the tip proposed (`calls`, the rule of the merge
   review card, `review.asked`).
2. For a landed task, the page of the tip that was merged (`Merged.merged_head`, never the merge
   commit on the base), else the newest page.
3. While a new round of the landing runs and its page is not made yet, the newest merge page,
   labeled "last proposal": the landing's round is past the round that page's record names. A
   proposal goes only with its page (`app/landing/propose_picture.py`), so the label stands from
   the round's start until its page is made; a new round on the same tip counts, since the
   round, not the tip, is the measure.
4. Else the newest page.
"""

import dataclasses
from typing import TYPE_CHECKING

import msgspec

from lem.board.inputs.explainer import Explainers
from lem.board.views.panel import explainers
from lem.board.views.panel.stopped import stopped
from lem.model.asks import made
from lem.model.landing.explainer import PAGE
from lem.records.holds import BreakerHold, OwnerHold

if TYPE_CHECKING:
    from lem.board.views.world import Seen, World
    from lem.records.record import Record
    from lem.records.task import Task

# The rows of the Overview, newest first.
type Rows = tuple[explainers.Placed, ...]
LAST = "last proposal"
CHANGED = "changed criterion"
PLAN = "plan"
# The states of a task whose landing runs a round or waits on its proposal.
LANDING = frozenset(("landing", "open"))


def explainers_card(world: World, seen: Seen, *, calls: bool) -> Explainers | None:
    """The card of the task `seen`, or None when it has no explainer page; `calls` says whether
    the merge review calls the owner on the tip proposed."""
    rows = changed(seen.record.task, explainers.placed_of(world, seen))
    if not rows:
        return None
    current, label = chosen(seen.record, rows, calls=calls)
    return Explainers(
        current=current.row,
        label=label,
        earlier=tuple(one.row for one in rows if one is not current),
    )


def chosen(
    record: Record, rows: Rows, *, calls: bool
) -> tuple[explainers.Placed, str | None]:
    """The row the card shows of `rows`, newest first, and its label."""
    found = first(rows, waiting(record, calls=calls))
    if found is not None:
        return found, None
    landing = record.landing
    if landing is not None and landing.merged is not None:
        merged = first(rows, frozenset((merge_name(landing.merged.merged_head),)))
        return merged or rows[0], None
    last = newest_merge(rows)
    if last is not None and proposing(record, last):
        return last, LAST
    return rows[0], None


def first(rows: Rows, names: frozenset[str]) -> explainers.Placed | None:
    """The newest row of `rows` whose page is one of `names`, or None."""
    return next((one for one in rows if one.name in names), None)


def newest_merge(rows: Rows) -> explainers.Placed | None:
    """The newest merge page of `rows`, or None."""
    merges = (one for one in rows if one.row.kind == explainers.MERGE)
    return next(merges, None)


def proposing(record: Record, last: explainers.Placed) -> bool:
    """Whether a new round of the task's landing runs past the round of its newest merge page
    `last`, whose page is not made yet: the start of a round writes the task `landing`
    (`model/landing/begin.py:begun`), and the proposal moves it back to `open`."""
    landing = record.landing
    if record.task.status not in LANDING or landing is None or last.round is None:
        return False
    return landing.merged is None and landing.round > last.round


def waiting(record: Record, *, calls: bool) -> frozenset[str]:
    """The names inside `explainer/` of the pages of the decisions that wait for the owner."""
    task = record.task
    names = [ask.explainer for ask in task.asks if made.waiting(ask)]
    names.extend(held(task))
    landing = record.landing
    if calls and landing is not None and landing.proposed is not None:
        names.append(merge_name(landing.proposed.tip))
    return frozenset(name for name in names if name)


def held(task: Task) -> tuple[str | None, ...]:
    """The page of the hold that waits for the owner: the breaker that holds the task, or his
    hold of a plan to read; none for any other hold."""
    hold = task.hold
    if isinstance(hold, BreakerHold):
        breaker = stopped(task)
        if breaker is None:
            return ()
        return (breaker.explainer,)
    if isinstance(hold, OwnerHold) and hold.on == PLAN:
        return (hold.explainer,)
    return ()


def changed(task: Task, rows: Rows) -> Rows:
    """The rows `rows`, each page an ask about a criterion's change carries named for it."""
    names = frozenset(ask.explainer for ask in task.asks if ask.change is not None)
    return tuple(as_changed(one, names) for one in rows)


def as_changed(
    one: explainers.Placed, names: frozenset[str | None]
) -> explainers.Placed:
    """The row `one`, as the page of a changed criterion when its page is one of `names`."""
    if one.name not in names:
        return one
    row = msgspec.structs.replace(one.row, kind=CHANGED)
    return dataclasses.replace(one, row=row)


def merge_name(tip: str) -> str:
    """The name inside `explainer/` of the merge page of `tip`."""
    return f"{tip}/{PAGE}"
