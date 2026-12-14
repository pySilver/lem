"""What a task's card says of it in one line, and that line's hover (`board_model.card_line` on
`main`): a wait of its checks or its merge, the owner's repair at the merge call while it runs
(`repairing`), an answered question's answer, else its newest state's line in the board's words,
with its state's label before it where the column does not say it already.

Its hover is `hovers.py`'s.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.board.views import merge_state, stopped, turns, words
from lem.model.landing import owner_repair
from lem.records.journal.landing import CheckEnd, CheckWait, MergeWait
from lem.records.journal.merge import LandAgain
from lem.records.journal.task import SpanMark, StateNoted, Summary
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.board.views.standing import Standing
    from lem.records.journal.entry import Entry
    from lem.records.record import Record
    from lem.records.task import Task

# What an investigation found, as a card says it before its line.
CALLS = MappingProxyType(
    {
        "small": "The cause",
        "full": "The cause",
        "not-a-bug": "No bug",
        "not-reproduced": "Not reproduced",
        "answer": "The answer",
    }
)
# Why a run waits behind the first in the line, by the wait's `why`.
BEHIND = MappingProxyType(
    {
        "landing": "which is a landing",
        "wanted": "which another task waits for",
        "longer": "which waits longer",
        "first": "which is first in the line",
    }
)
WAITING = frozenset(("landing", "open"))
# The card's line while the owner's repair at the merge call of the proposed tip runs
# (`docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md`, criterion 3): its builder
# works, or it waits for his words of what to repair.
REPAIRS = "A builder makes your repair, then one review round reads it"
ASKS = "Your repair waits for what it should change: answer in the task's thread"


def line(record: Record, standing: Standing, title: str) -> str:
    """The card's line in the column titled `title`."""
    end = stopped.ended(record)
    if end is not None:
        return words.capital(stopped.line(record, end))
    waits = (
        waiting(record)
        or merge_state.said(record)
        or repairing(record)
        or answered(record.task)
    )
    if waits is not None:
        return waits
    shown = turns.said(record, standing.label) or said(record)
    if not shown:
        return standing.label
    label = standing.label
    repeats = label == title or shown.lower().startswith(label.lower())
    return words.capital(shown) if repeats else f"{label}: {shown}"


def repairing(record: Record) -> str | None:
    """While the owner's repair at the merge call of the proposed tip of an open pull request
    has not ended (`owner_repair.running`): that a builder makes it, or that it waits for his
    words of what to repair; else None. Nothing merges that tip meanwhile."""
    if record.task.status != "open":
        return None
    found = owner_repair.running(record.landing or Landing())
    if found is None:
        return None
    return ASKS if found.what is None else REPAIRS


def answered(task: Task) -> str | None:
    """The answer of a question its investigation answered, or None."""
    found = task.investigation
    if task.status != "answered" or found is None or found.call is None:
        return None
    call = CALLS[found.call]
    return f"{call}: {found.line}" if found.line else call


def said(record: Record) -> str:
    """The newest state's line in the board's words; "" with none."""
    noted = newest_state(record.journal)
    if noted is None or not noted.line:
        return ""
    talked = any(
        span.name == "plan-talk" and span.end is not None and span.end <= noted.at
        for span in record.task.spans
    )
    return words.said(noted.line, talked=talked)


def newest_state(journal: tuple[Entry, ...]) -> StateNoted | None:
    """The newest state of the journal, the one a summary keeps among them."""
    for entry in reversed(journal):
        if isinstance(entry, StateNoted):
            return entry
        if isinstance(entry, Summary):
            return entry.last_state
    return None


def waiting(record: Record) -> str | None:
    """What a landing or an open task waits for now, when its newest checks' or merge's entry
    is a wait; else None, also after the end of the checks' wait for the tests that run one at a
    time, and for a merge's wait that `merge_wait` takes as over."""
    if record.task.status not in WAITING:
        return None
    entries = filter(wait_mark, reversed(record.journal))
    newest = next(entries, None)
    if isinstance(newest, MergeWait):
        return merge_wait(record, newest)
    if isinstance(newest, CheckWait) and newest.serial != "end":
        return checks_wait(newest)
    return None


def merge_wait(record: Record, wait: MergeWait) -> str | None:
    """The words of the merge's wait `wait` for another task's merge; None once a merge
    call on record came at or after it, or while the owner's repair of the proposed tip that
    he asked for at or after it runs (`repairing` says that repair)."""
    called = merge_state.current(record)
    if called is not None and called.at >= wait.at:
        return None
    found = owner_repair.running(record.landing or Landing())
    if found is not None and found.at >= wait.at:
        return None
    behind = wait.behind or "another task"
    return f"Waits for the merge of {behind}"


def wait_mark(entry: Entry) -> bool:
    """A wait, or a mark that ends an earlier wait."""
    if isinstance(entry, SpanMark):
        return entry.name == "checks" and entry.edge == "start"
    if isinstance(entry, StateNoted):
        return entry.status != "landing" and entry.hold is None
    return isinstance(entry, CheckWait | CheckEnd | MergeWait | LandAgain)


def checks_wait(wait: CheckWait) -> str:
    """The words of a wait of the checks: for the tests that run one at a time, for a place, or
    behind another run; or, for a wait the release before wrote, for its turn to start a minute
    after the last landing started, or for the load, which no wait of this release names."""
    if wait.serial == "wait":
        return "Its checks wait for the tests that run one at a time"
    if wait.held is not None:
        return f"Its checks wait for a place: {wait.held} of {wait.places} are held"
    if wait.behind:
        repo = wait.behind_repo.rpartition("/")[2] if wait.behind_repo else ""
        name = f"{wait.behind} of {repo}" if repo else wait.behind
        why = BEHIND[wait.why or "first"]
        return f"Its checks wait behind {name}, {why}"
    if wait.after:
        left = (
            "" if wait.starts_in is None else f"; the next start in {wait.starts_in} s"
        )
        return f"Waits for its turn to start{left}"
    return f"Waits for the load: {wait.load}, starts below {wait.start_below}"
