"""`lem criteria grill SLUG failed`: an agent of the grilling gave no answer (an error of its
agent, an exit that is not 0, no answer file, or an answer that `done` refused), and why; the
fallback seat stands in for it once when it can (`grill_seats.stand_in`), and the session starts
that agent on the same brief (`stages/interview.md`, step 5).
"""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.criteria import grill_brief, grill_seats, where
from lem.app.decisions.writing import written
from lem.kernel import clock
from lem.model.criteria import grilling
from lem.records.base import Frozen
from lem.records.grilling import Grill

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.decisions.writing import Change
    from lem.records.record import Record


class Failed(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """An agent that failed, and the agent to start in its place with its answer file, or
    None."""

    failed: Grill
    stand_in: grill_brief.Assigned | None


def closing_of(
    grill: Grill, said: str, sub: grill_seats.Seated | None
) -> tuple[Grill, ...]:
    """The agent `grill` failed for the reason `said`, and the fallback `sub` started in its
    place when there is one."""
    now = clock.now()
    gone = replace(grill, ended=now, failed=said)
    if sub is None:
        return (gone,)
    fresh = Grill(
        name=sub.name,
        seat=sub.seat,
        agent=sub.agent,
        stood_in_for=grill.name,
        started=now,
    )
    return gone, fresh


def assigned_one(
    here: where.Here, sub: grill_seats.Seated | None
) -> grill_brief.Assigned | None:
    """The fallback to start, with its answer file, or None."""
    return None if sub is None else grill_brief.assigned(here, (sub,))[0]


def failure_of(
    name: str, said: str, here: where.Here, record: Record
) -> tuple[Change, Failed]:
    """The failure of the agent `name` for the reason `said`, with the fallback that stands
    in for it when one can, on the record as it is."""
    known, grill = grilling.grill_of(record.task, name)
    sub = grill_seats.stand_in(here.workspace.checkout, known, name)
    closing = closing_of(grill, said, sub)
    task = grilling.closed(record.task, grill, closing)
    return partial(replace, task=task), Failed(
        failed=closing[0], stand_in=assigned_one(here, sub)
    )


def failed(folder: Path, slug: str, name: str, why: str) -> Failed:
    """`lem criteria grill SLUG failed --seat NAME --why WHY`: the agent failed, and the
    fallback stands in for it when it can; `why` is kept on one line."""
    said = " ".join(why.split())
    here = where.here_of(folder, slug)
    make = partial(failure_of, name, said, here)
    return written(here.workspace.state, slug, make)
