"""The seats of a grilling: the experts' seats whose agent this machine has, two of two model
families where both start; where fewer than two start, the fallback seat of the same lab takes
the second place (the owner, 2026-12-02: "it should be possible to run a review with Agent from
the same lab. Typical fallback behavior"). With `seats.fallback = false`, or a fallback that is
the seat already there, one agent grills alone, and the page says so; with no seat that starts
here, nobody grills, and `start` says so.

Each agent is known by its number among the agents of the grilling, 1, 2, ..., never by its
agent and model, which two seats may share. The same fallback stands in once, only when the
session asks for it (`--stand-in`), for an agent that reported an error while time was left,
when it does not grill already.
"""

import os
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.records.grilling import Grill
from lem.settings import experts, seats
from lem.settings.load import settings_of

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from lem.records.grilling import Grilling

FALLBACK = "fallback"
# Two agents grill at most: two lists, each read alone.
PAIR = 2


class Seated(seats.Seat, frozen=True, kw_only=True, omit_defaults=False):
    """One agent of the grilling as the harness starts it: its seat's parts, its number, its
    name, and the number of the agent it stands in for."""

    number: int
    name: str
    stood_in_for: int | None = None


def fallback_of(checkout: Path, taken: set[str]) -> seats.Seat | None:
    """The fallback seat when it is one, no agent of the grilling sits in it (`taken`), and
    its agent is on this machine; else None."""
    line = settings_of(checkout).settings.seats.fallback
    if line is False or line in taken:
        return None
    found = seats.split(line)
    if found.agent == experts.CLAUDE:
        return found
    return found if experts.answers(found.agent, os.environ) else None


def seated_of(found: seats.Seat, number: int, otherwise: str) -> Seated:
    """The seat `found` as the agent `number` of the grilling, named for its model, else
    `otherwise`."""
    return Seated(
        agent=found.agent,
        model=found.model,
        effort=found.effort,
        seat=found.seat,
        number=number,
        name=experts.name_of(found.model, otherwise),
    )


def chosen(checkout: Path) -> tuple[Seated, ...]:
    """The agents of a new grilling: the experts that start here, and the fallback for the
    second when fewer than two do; none when no seat starts here."""
    listed = experts.experts_of(settings_of(checkout).settings.seats, os.environ)
    named = tuple(
        seated_of(one, number, one.place)
        for number, one in enumerate((one for one in listed if one.here), 1)
    )
    found = fallback_of(checkout, {one.seat for one in named})
    if found is None or len(named) >= PAIR:
        return named
    return (*named, seated_of(found, len(named) + 1, FALLBACK))


def stand_in(checkout: Path, grilling: Grilling, failed: int) -> Seated | None:
    """The fallback for the agent `failed`, when it grills not already and that agent stood
    in for none."""
    grills = grilling.grills
    found = fallback_of(checkout, {one.seat for one in grills})
    gone = next(one for one in grills if one.number == failed)
    if found is None or gone.stood_in_for is not None:
        return None
    return replace(seated_of(found, len(grills) + 1, FALLBACK), stood_in_for=failed)


def grill_on(seated: Seated, now: datetime) -> Grill:
    """The agent on `seated` as the record keeps it, started at `now`."""
    return Grill(
        number=seated.number,
        name=seated.name,
        seat=seated.seat,
        agent=seated.agent,
        stood_in_for=seated.stood_in_for,
        started=now,
    )


def standing_for(
    checkout: Path, found: Grilling, gone: Grill
) -> tuple[tuple[Grill, Grill], Seated]:
    """The agent `gone` of `found`, which failed, and the fallback started in its place, as
    the session asked; refused when the fallback is off or not on this machine, when it sits
    in the grilling already, or when `gone` stood in itself."""
    sub = stand_in(checkout, found, gone.number)
    if sub is None:
        raise Refusal(
            "grill-stand-in",
            f"no fallback can stand in for agent {gone.number}: the fallback seat is off or "
            "not on this machine, sits in this grilling already, or that agent stood in itself",
            "close the agent with --why alone",
        )
    return (gone, grill_on(sub, gone.ended or gone.started)), sub
