"""`lem criteria grill SLUG start`: the grilling of the criteria starts, at the same moment as the
personas' read or alone when the read is skipped (`stages/interview.md`, step 5).

It reads `criteria.md` of the task's folder, the text the owner's page shows, and keeps its mark,
its load and how many criteria it has; writes the brief (`grill_brief.py`); and gives each agent
to start with its answer file, as the harness starts the experts (`ask-experts`).
"""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.criteria import grill_brief, grill_seats, grilled, texts, where
from lem.app.decisions.writing import written
from lem.kernel import clock
from lem.model.criteria import grilling
from lem.records.base import Frozen
from lem.records.grilling import Grill, Grilling

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.decisions.writing import Change
    from lem.records.record import Record

MINUTES = int(grilling.BOUND.total_seconds() // 60)


class Started(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The grilling that starts: its brief, the checkout every agent reads, how many minutes
    the owner's page waits for it at most, and each agent to start."""

    task: str
    brief: str
    worktree: str
    minutes: int
    seats: tuple[grill_brief.Assigned, ...]


def grilling_of(here: where.Here, seated: tuple[grill_seats.Seated, ...]) -> Grilling:
    """A grilling that starts now on `criteria.md` of the task's folder, with an agent on
    each seat."""
    sheet = texts.sheet_at(here.sheet, grilled.THE_CRITERIA)
    now = clock.now()
    digest, load = grilled.marks_of(sheet)
    grills = (
        Grill(
            name=one.name,
            seat=one.seat,
            agent=one.agent,
            stood_in_for=one.stood_in_for,
            started=now,
        )
        for one in seated
    )
    return Grilling(
        started=now,
        digest=digest,
        load=load,
        criteria=len(sheet.criteria),
        grills=tuple(grills),
    )


def make(found: Grilling, record: Record) -> tuple[Change, Grilling]:
    """The write of the grilling that starts, on the record as it is."""
    task = grilling.begun(record.task, found)
    return partial(replace, task=task), found


def started(folder: Path, slug: str) -> Started:
    """`lem criteria grill SLUG start`: keep the grilling on the record, write the brief, and
    give each agent to start."""
    here = where.here_of(folder, slug)
    checkout = here.workspace.checkout
    seated = grill_seats.chosen(checkout)
    found = grilling_of(here, seated)
    written(here.workspace.state, slug, partial(make, found))
    return Started(
        task=slug,
        brief=str(grill_brief.written_brief(here)),
        worktree=str(checkout),
        minutes=MINUTES,
        seats=grill_brief.assigned(here, seated),
    )
