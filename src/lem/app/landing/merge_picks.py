"""The decisions taken for the owner in the pull request's text, also one taken after it opened
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, criterion 3 and task 2; the levels
but Lem's since decision 14 of `docs/plans/2026-12-09-second-look-opens-with-what-changed.md`).

Each decision taken for the owner, by Lem or by any level of the ladder but his
(`merge_fold.lines`), is a line the text must hold, in the form of the decisions' part
(`pr_decisions.py`). In a text with the fold "Decided without a person" it
goes into that fold, its line alone, with no story (`merge_fold.py`), also in a text an earlier
release wrote with each story in it; the merge agent reads the story from the record. In a text
that Lem 0.4.26 wrote, with no such fold, it goes under the heading of the decisions' part: in
place of its `none`, after its last line, or under a heading of its own at the end when the text
has none (the fast track listed its decisions only when it had some). A decision written before
the proposal is in its text already, so the edit adds only the lines that are missing, counted
once (`merge_notes.body_of`, `missing`): a later decision whose line is the same as an earlier
one's (Yes, No, then Yes again for the same reason) gets a line of its own
(`docs/plans/2026-12-11-pull-request-text-fits-github-limit.md`, task 1, decision 23).

`lines` gives Lem's own decisions only (`--by lem`: one the session of a task that runs without
the owner took from the project's settings and notes, a pick or a guess Lem 0.4.26 took for a task
that went alone, or one Lem took before the task had a lead), the options Lem took for the owner
that his Inbox questions list (`addons/inbox/alone_plan.py`).
"""

from collections import Counter
from typing import TYPE_CHECKING

from lem.app.landing import merge_fold, pr_decisions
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
    """The lines of `wanted` that the text `body` does not hold, each counted: a line `wanted`
    gives more often than `body` holds it is missing that many more times, in the order of
    `wanted`."""
    held = Counter(body.splitlines())
    lacking: list[str] = []
    for line in wanted:
        if held[line]:
            held[line] -= 1
        else:
            lacking.append(line)
    return tuple(lacking)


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


def placed(body: str, added: tuple[str, ...]) -> str:
    """The text with each line of `added`, the lines `missing` found it lacks, with no second
    count: in the fold of the decisions taken without a person, else under the decisions'
    heading."""
    if not added:
        return body
    rows = body.rstrip("\n").splitlines()
    if merge_fold.OPENING in rows:
        return merge_fold.placed(rows, "\n".join(added))
    heading = next((one for one in HEADINGS if one in rows), None)
    if heading is None:
        rows.extend(("", HEADINGS[1], ""))
        return joined(rows, added, len(rows))
    return joined(rows, added, section_end(rows, rows.index(heading) + 1))
