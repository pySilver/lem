"""Which events of a task explain its chart on Timeline (criterion 6 of
`docs/plans/2026-12-13-each-tab-opens-with-an-overview.md`): the owner's decisions, the holds and
their end, the changes of a criterion, the failed or refused runs of the checks and the newest
run, each new round of the landing with its cause (the checks run again), a run that the checks
ran again after in the same round with its cause (its own line, which says why, such as
`model/landing/checks_next.py`: origin's base moved, so the branch goes onto it; or the round of
the review between, whose must-fix a builder repaired), and the end of the task. Every other
event goes in the tab's fold.

The feed's sources (`activity/happenings.py`, `journal_told.py`) keep the output the Activity
shows. This module reads the task's journal beside them and marks each row they give an entry by
its moment and its words, so that Timeline splits the feed's whole list, before any cut. A
command's row gets its run's facts too: its result, its run's start (`checks_result.ended`, the
start of the run's `checks` span) and its last line; a refused run's end its reason; a new round
the line of the move it made, which says why the checks run again."""

from collections import defaultdict, deque
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from lem.board.views.activity import journal_told, tell_task
from lem.model.landing import checks_result
from lem.records.decisions import Breaker, CriterionChanged, Taken
from lem.records.journal.landing import CheckEnd, ReviewRound
from lem.records.journal.merge import LandAgain, MergeNoted
from lem.records.journal.task import (
    CriteriaNoted,
    DecisionNoted,
    OwnerAct,
    StateNoted,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from datetime import datetime

    from lem.board.views.activity.told import Told
    from lem.records.journal.entry import Entry
    from lem.records.record import Record
    from lem.records.task import Task

# The ends of a task (`model/task/claim.py`, `ENDED`); a landed task's end is its merge.
ENDS = frozenset(("landed", "dropped", "answered"))
# The outcomes of a run that failed.
FAILED = frozenset(("red", "refused"))
# The acts of the owner that decide nothing: a session he opened, a merge he saw.
ROUTINE = frozenset(("session", "seen"))


class Mark(NamedTuple):
    """What Timeline knows of one row beside its words: whether it explains the chart; for a
    command, its run's facts; for a refused run's end, its reason; for a new round, its cause."""

    shown: bool = False
    ran: checks_result.Ran | None = None
    start: datetime | None = None
    reason: str = ""
    cause: str = ""


class Journal(NamedTuple):
    """The facts of the journal a row's mark needs: the record, whether a merge is on record,
    the newest end of the checks, the places of the runs the checks ran again after in the same
    round and of the review rounds between, their cause (`again`), and whether the newest move
    so far was a hold."""

    record: Record
    merged: bool
    newest: CheckEnd | None
    again: frozenset[int] = frozenset()
    held: bool = False


# A row of an entry, by its moment and its words, as `happenings.by_entry` gives it.
type Key = tuple[datetime, Told]
type Marks = dict[Key, deque[Mark]]
# The place of a run that the checks ran again after, and the place of the run after it.
type Again = tuple[int, int]


def marks_of(record: Record) -> Marks:
    """The mark of each row of the task's journal, in the journal's order for rows of one key."""
    found: Marks = defaultdict(deque)
    for key, mark in every(record):
        found[key].append(mark)
    return found


def every(record: Record) -> Iterator[tuple[Key, Mark]]:
    """Each row of the journal by its key, with its mark, in the journal's order."""
    journal = Journal(
        record=record,
        merged=any(isinstance(entry, MergeNoted) for entry in record.journal),
        newest=checks_result.newest(record),
        again=ran_again(record.journal),
    )
    for place, entry in enumerate(record.journal):
        yield from keyed(entry, place, journal)
        if isinstance(entry, StateNoted):
            journal = journal._replace(held=entry.hold is not None)


def ran_again(journal: tuple[Entry, ...]) -> frozenset[int]:
    """The places of the runs of the checks that did not fail and that another run followed in
    the same round, with no new round of the landing (`LandAgain`) between them, and of each
    round of the review between such a run and the next: the cause. A run's line says why the
    checks ran again when nothing came between, as the step due after it (`checks_next.line`),
    such as origin's base that moved under it; a round of the review between them is the review
    whose must-fix a builder repaired before the checks ran again, which in the preparing phase
    writes no `LandAgain` (`model/landing/begin.py`, `begun`)."""
    spans = again_spans(journal)
    runs = frozenset(start for start, _ in spans)
    return runs | frozenset(reviews_between(journal, spans))


def again_spans(journal: tuple[Entry, ...]) -> tuple[Again, ...]:
    """The place of each run of the checks that did not fail and that another run followed
    with no new round of the landing between, with the place of that next run."""
    marked = [
        (place, entry)
        for place, entry in enumerate(journal)
        if isinstance(entry, CheckEnd | LandAgain)
    ]
    return tuple(
        (place, later)
        for (place, entry), (later, after) in pairwise(marked)
        if isinstance(after, CheckEnd) and passed_or_stopped(entry)
    )


def reviews_between(
    journal: tuple[Entry, ...], spans: tuple[Again, ...]
) -> Iterator[int]:
    """The places of the rounds of the review inside each span of `spans`."""
    return (
        between
        for start, end in spans
        for between in range(start + 1, end)
        if isinstance(journal[between], ReviewRound)
    )


def passed_or_stopped(entry: Entry) -> bool:
    """Whether the entry is a run of the checks that did not fail."""
    return isinstance(entry, CheckEnd) and entry.outcome not in FAILED


def keyed(entry: Entry, place: int, journal: Journal) -> Iterator[tuple[Key, Mark]]:
    """Each row of the entry at `place` of the journal by its key, with its mark."""
    rows = journal_told.told_of(entry, journal.record.task)
    found = marks(entry, place, journal, len(rows))
    for told, mark in zip(rows, found, strict=True):
        yield (entry.at, told), mark


def explains(entry: Entry, place: int, journal: Journal) -> bool:
    """Whether the entry at `place` of the journal explains the chart: a move ends a hold when
    the move before it was one."""
    found: bool
    match entry:
        case OwnerAct():
            found = entry.act not in ROUTINE
        case DecisionNoted():
            found = decided(entry, journal.record.task)
        case CriteriaNoted():
            found = entry.event == "approved" and entry.by == "owner"
        case StateNoted():
            found = entry.hold is not None or journal.held or ended(entry, journal)
        case CheckEnd():
            found = (
                entry.outcome in FAILED
                or entry is journal.newest
                or place in journal.again
            )
        case ReviewRound():
            found = place in journal.again
        case _:
            found = isinstance(entry, LandAgain | MergeNoted)
    return found


def decided(entry: DecisionNoted, task: Task) -> bool:
    """A decision of the owner's, or one Lem took when his card waited; a breaker; a change
    of a criterion."""
    same = (one for one in task.decisions if one.id == entry.id)
    found = next(same, None)
    if isinstance(found, Taken):
        return found.by == "owner" or found.waited is not None
    return isinstance(found, Breaker | CriterionChanged)


def ended(entry: StateNoted, journal: Journal) -> bool:
    """A move to the task's end, when no merge on record says it."""
    return entry.status in ENDS and not journal.merged


def marks(entry: Entry, place: int, journal: Journal, rows: int) -> tuple[Mark, ...]:
    """The marks of the `rows` rows of the entry at `place` of the journal."""
    record = journal.record
    shown = explains(entry, place, journal)
    if isinstance(entry, CheckEnd):
        return run_marks(entry, record, shown=shown)
    if isinstance(entry, LandAgain):
        return (Mark(shown=shown, cause=cause_of(record, place)),)
    return (Mark(shown=shown),) * rows


def run_marks(end: CheckEnd, record: Record, *, shown: bool) -> tuple[Mark, ...]:
    """Each command of a run with its facts, then the run's end with a refused run's reason:
    the rows `tell_checks.ended` gives, in its order."""
    run = checks_result.ended(end, record.task.spans)
    commands = tuple(Mark(shown, ran, run.start) for ran in run.commands)
    return (*commands, Mark(shown=shown, reason=run.reason or ""))


def cause_of(record: Record, place: int) -> str:
    """Why a new round of the landing began: the line of the move to `landing` it wrote in the
    same moment (`model/landing/begin.py`, `begun`), in the feed's words."""
    again = record.journal[place]
    after = record.journal[place + 1 : place + 2]
    for entry in after:
        if isinstance(entry, StateNoted) and entry.at == again.at:
            return tell_task.state(entry, record.task).text
    return ""
