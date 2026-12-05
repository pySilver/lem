"""The options Lem took for the owner in the pull request's text, also one taken after it opened
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, criterion 3 and task 2).

Each decision of Lem's (`--by lem`: a pick of a task that goes alone, a guess of its session, or
one Lem took before the task had a lead) is a line the text must hold, in the form of the
decisions' part (`pr_decisions.py`), under the heading of that part: in place of its `none`,
after its last line, or under a heading of its own at the end when the text has none (the fast
track lists its decisions only when it has some). A decision written before the proposal is in
its text already, so the edit adds only the lines that are missing (`merge_notes.body_of`).
"""

from typing import TYPE_CHECKING

from lem.app.landing import pr_decisions
from lem.model.landing import green_owner
from lem.records.decisions import Taken

if TYPE_CHECKING:
    from lem.model.decisions.experts import OneLab
    from lem.records.record import Record

HEADINGS = ("## Decisions of the build", "## Decisions")
NONE = "none"


def one_lab_of(record: Record) -> OneLab:
    """The pull request's `branch.one_lab`, as the proposal on record took it."""
    landing = record.landing
    return green_owner.one_lab(landing.proposed if landing else None)


def lines(record: Record) -> tuple[str, ...]:
    """The line of each decision of Lem's, as the decisions' part of the text writes it."""
    one_lab = one_lab_of(record)
    return tuple(
        pr_decisions.line_of(found, one_lab)
        for found in record.task.decisions
        if isinstance(found, Taken) and found.by == "lem"
    )


def missing(body: str, wanted: tuple[str, ...]) -> tuple[str, ...]:
    """The lines of `wanted` that the text `body` does not hold."""
    shown = set(body.splitlines())
    return tuple(line for line in wanted if line not in shown)


def listed(row: str) -> bool:
    """Whether `row` is a line of the decisions' part: a decision, or its `none`."""
    return row.startswith("- ") or row == NONE


def section_end(rows: list[str], start: int) -> int:
    """The place after the last line of the decisions' part that opens at `start`: its last
    decision or its `none`, else its heading."""
    last = start
    for place, row in enumerate(rows[start:], start=start):
        if row.startswith("## "):
            break
        if listed(row):
            last = place + 1
    return last


def joined(rows: list[str], added: tuple[str, ...], end: int) -> str:
    """The rows with `added` at the place `end`, in place of a `none` just before it."""
    kept = end
    if end and rows[end - 1] == NONE:
        kept = end - 1
    before = rows[:kept]
    after = rows[end:]
    return "\n".join((*before, *added, *after, ""))


def placed(body: str, wanted: tuple[str, ...]) -> str:
    """The text with each line of `wanted` it lacks under the decisions' heading."""
    added = missing(body, wanted)
    if not added:
        return body
    rows = body.rstrip("\n").splitlines()
    heading = next((one for one in HEADINGS if one in rows), None)
    if heading is None:
        rows.extend(("", HEADINGS[1], ""))
        return joined(rows, added, len(rows))
    return joined(rows, added, section_end(rows, rows.index(heading) + 1))
