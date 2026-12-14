"""The summary entry that a release before folded an old ended task's journal into
(`project.summary_of` on `main`), as its readers take it: the summary an earlier fold left, else
one of nothing from the task's own moments (`past_of`), and the last state with its line, why
the task ended (`last_state_of`). This release folds no journal: it deletes an old task whole
(`wipe.py`), and a record that a release before folded still reads, while a live step keeps it.
"""

from typing import TYPE_CHECKING

from lem.records.journal.task import StateNoted, Summary

if TYPE_CHECKING:
    from lem.records.journal.entry import Entry
    from lem.records.record import Record


def past_of(record: Record) -> Summary:
    """The summary an earlier fold left, else one of nothing from the task's own moments."""
    found = (one for one in record.journal if isinstance(one, Summary))
    task = record.task
    nothing = Summary(
        at=task.opened, statuses=(), first=task.opened, last=task.since, entries=0
    )
    return next(found, nothing)


def states_of(entries: tuple[Entry, ...]) -> list[StateNoted]:
    """The journal's states, oldest first."""
    return [one for one in entries if isinstance(one, StateNoted)]


def last_state_of(past: Summary, entries: tuple[Entry, ...]) -> StateNoted | None:
    """The newest state, with its line: why the task ended."""
    states = states_of(entries)
    return states[-1] if states else past.last_state
