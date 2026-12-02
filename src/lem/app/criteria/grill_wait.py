"""`lem criteria grill SLUG wait`: the wait of the owner's page for the grilling, which the
session starts in the background (`stages/interview.md`, step 5), and a fresh session first
(`prompts/session.md`). It does two things: it ends when no agent is open, which wakes the
session, and past the bound it writes the cut at once; then it prints what `lem criteria
grilled` prints (`grilled.py`), which the page takes.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.criteria import grilled, where
from lem.app.decisions.writing import updated
from lem.kernel import clock
from lem.model.criteria import grilling

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.model.criteria.grill_lines import Told
    from lem.records.record import Record

# Seconds between two looks of `wait` (a guess, as `lem session wait` takes).
EVERY = 10.0


def cut_of(record: Record) -> Record:
    """The record with its grilling cut now, when the bound has passed."""
    return replace(record, task=grilling.cut(record.task, clock.now()))


def waited(folder: Path, slug: str, pause: Callable[[float], None]) -> Told:
    """`lem criteria grill SLUG wait`: look until no agent is open, or write the cut at the
    bound; then what the grilling found."""
    here = where.here_of(folder, slug)
    task = here.read().task
    while grilling.holds(task):
        found = task.criteria.grilling
        if found is not None and grilling.past(found, clock.now()):
            task = updated(here.workspace.state, slug, cut_of).task
        else:
            pause(EVERY)
            task = here.read().task
    return grilled.told_of(here)
