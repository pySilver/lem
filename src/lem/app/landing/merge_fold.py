"""A decision Lem took after the pull request opened, put into the fold "Decided without a
person" of its text (`docs/plans/2026-12-07-explainer-at-each-approval.md`, task 5, question 11
of its plan talk): its line in place of the fold's own `none`, its first row, else before the
fold's own `</details>`, each with its story after it where one is stored, as the proposal writes
it (`pr_folds.told`). A `none` inside an earlier decision's story stays, and a tag inside a code
fence of the build's notes opens and closes no fold (`model/asks/fold_depths.py`). A text with
no such fold, one that Lem 0.4.26 wrote, keeps the rule of the decisions' heading
(`merge_picks.placed`).
"""

from typing import TYPE_CHECKING

from lem.app.landing import pr_folds
from lem.model.asks import fold_depths
from lem.model.criteria import fences
from lem.records.decisions import Taken

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.app.landing.pr_inputs import Lines
    from lem.model.decisions.experts import OneLab
    from lem.records.record import Record

OPENING = pr_folds.opening(pr_folds.WITHOUT)
# The place of the fold's own `none`, after its opening and a blank line (`pr_folds.fold`).
FIRST = 2


def stories(record: Record, one_lab: OneLab) -> Mapping[str, Lines]:
    """Each decision of Lem's by its line, with its story after it, as the fold holds it."""
    told = (
        pr_folds.told(found, one_lab)
        for found in record.task.decisions
        if isinstance(found, Taken) and found.by == "lem"
    )
    return {one[0]: one[1:] for one in told}


def close_of(rows: list[str], start: int) -> int:
    """The place of the `</details>` that closes the fold opened at `start`, past each fold
    inside it and each tag inside a code fence; the end of the rows when none closes it."""
    code = {row for fence in fences.fences(rows) for row in fold_depths.rows_of(fence)}
    depth = 0
    for place, row in enumerate(rows[start:], start=start):
        if place in code:
            continue
        depth = fold_depths.deeper(depth, row)
        if not depth:
            return place
    return len(rows)


def joined(rows: list[str], lines: str, cut: tuple[int, int]) -> str:
    """The rows with `lines` in place of the rows from `cut`'s first place to its second."""
    head = rows[: cut[0]]
    tail = rows[cut[1] :]
    return "\n".join((*head, lines, *tail, ""))


def written(added: tuple[str, ...], told: Mapping[str, Lines]) -> str:
    """Each line of `added` with its story of `told` after it, as one text with no blank line
    at its end."""
    shown: list[str] = []
    for one in added:
        shown.extend((one, *told.get(one, ())))
    return "\n".join(shown).rstrip("\n")


def placed(rows: list[str], lines: str) -> str:
    """The rows with `lines` in the fold: in place of its own `none`, its first row, else
    before its closing tag, a blank line on each side."""
    start = rows.index(OPENING)
    end = close_of(rows, start)
    at = start + FIRST
    if at < end and rows[at] == pr_folds.NONE:
        return joined(rows, lines, (at, at + 1))
    kept = end - 1 if rows[end - 1] == "" else end
    return joined(rows, f"\n{lines}\n", (kept, end))
