"""The seats of a grilling: the experts' seats whose agent this machine has, two of two model
families where both start; where fewer than two start, the fallback seat of the same lab stands
in for the one that cannot (the owner, 2026-12-02: "it should be possible to run a review with
Agent from the same lab. Typical fallback behavior"). With `seats.fallback = false`, or a
fallback that is the seat already there, one agent grills alone, and the page says so.

The same fallback stands in once for an agent that failed, when it does not grill already.
"""

import os
from typing import TYPE_CHECKING

from lem.settings import experts, seats
from lem.settings.load import settings_of

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.records.grilling import Grilling

FALLBACK = "fallback"
# Two agents grill at most: two lists, each read alone.
PAIR = 2


class Seated(seats.Seat, frozen=True, kw_only=True, omit_defaults=False):
    """One agent of the grilling as the harness starts it: its seat's parts, its name, and the
    agent it stands in for."""

    name: str
    stood_in_for: str | None = None


def fallback_of(checkout: Path, environ: Mapping[str, str]) -> seats.Seat | None:
    """The fallback seat when it is one and its agent is on this machine, or None."""
    line = settings_of(checkout, environ).settings.seats.fallback
    if line is False:
        return None
    found = seats.split(line)
    here = found.agent == experts.CLAUDE or experts.answers(found.agent, environ)
    return found if here else None


def standing_in(found: seats.Seat, taken: set[str], missing: str | None) -> Seated:
    """The fallback as an agent of the grilling, with a name no other agent takes."""
    name = experts.name_of(found.model, FALLBACK)
    return Seated(
        agent=found.agent,
        model=found.model,
        effort=found.effort,
        seat=found.seat,
        name=FALLBACK if name in taken else name,
        stood_in_for=missing,
    )


def seated_of(expert: experts.Expert) -> Seated:
    """An expert's seat as an agent of the grilling, named as the experts' records name it."""
    return Seated(
        agent=expert.agent,
        model=expert.model,
        effort=expert.effort,
        seat=expert.seat,
        name=experts.name_of(expert.model, expert.place),
    )


def joins(found: seats.Seat | None, here: list[Seated]) -> bool:
    """Whether the fallback `found` joins the experts `here`: fewer than two of them start,
    and it is no seat of theirs."""
    if found is None or len(here) >= PAIR:
        return False
    return found.seat not in {one.seat for one in here}


def chosen(checkout: Path) -> tuple[Seated, ...]:
    """The agents of a new grilling: the experts that start here, and the fallback for the
    second when fewer than two do, in place of the first that cannot start."""
    listed = experts.experts_of(settings_of(checkout).settings.seats, os.environ)
    here = [seated_of(one) for one in listed if one.here]
    absent = [seated_of(one).name for one in listed if not one.here]
    found = fallback_of(checkout, os.environ)
    if found is None or not joins(found, here):
        return tuple(here)
    missing = absent[0] if absent else None
    return (*here, standing_in(found, {one.name for one in here}, missing))


def stand_in(checkout: Path, grilling: Grilling, failed: str) -> Seated | None:
    """The fallback for the agent `failed`, when it grills not already and that agent stood
    in for none."""
    found = fallback_of(checkout, os.environ)
    grills = grilling.grills
    gone = next(one for one in grills if one.name == failed)
    lines = {one.seat for one in grills}
    if found is None or found.seat in lines or gone.stood_in_for is not None:
        return None
    return standing_in(found, {one.name for one in grills}, failed)
