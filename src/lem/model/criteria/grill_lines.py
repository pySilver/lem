"""The grilling as its readers show it: one line for each agent, one for each obstacle, and the
short view, with the line that one agent grilled alone and the one that the criteria changed
after the grilling (`lem criteria grilled`).

A grilling agent that did not end, or that failed, is said in its own line, and its obstacles are
never counted as none: only an agent that ended says "no obstacle".
"""

from typing import TYPE_CHECKING

from lem.model.criteria import grilled, grilling
from lem.records.base import Frozen
from lem.records.grilling import Grilling

if TYPE_CHECKING:
    from lem.records.grilling import Grill
    from lem.records.task import Task

# The mark of a set of criteria as an approval keeps it, and their load.
type Marks = tuple[str, str | None]

ALONE = "One agent alone grilled the criteria: this machine has no second seat for it."
BEFORE = "These obstacles are of the criteria before the change: nobody grilled the new text."
MINUTES = int(grilling.BOUND.total_seconds() // 60)


class Told(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """What `lem criteria grilled` gives: whether the grilling still holds the owner's page,
    the line of each agent and the lines above them, each obstacle as one line, the short
    view, the obstacles with the agents that named them, and the grilling as its record keeps
    it, each agent's own list whole; None and nothing when no grilling is on record."""

    task: str
    holds: bool = False
    checks: tuple[str, ...] = ()
    obstacles: tuple[str, ...] = ()
    view: tuple[str, ...] = ()
    merged: tuple[grilled.Merged, ...] = ()
    grilling: Grilling | None = None


def ended_line(grill: Grill) -> str:
    """The line of an agent that ended: how many obstacles it named, and whom it stood in
    for."""
    count = len(grill.obstacles)
    found = "no obstacle"
    if count:
        found = f"{count} obstacle" if count == 1 else f"{count} obstacles"
    said = f"read the criteria against the code: {found}."
    whom = grill.stood_in_for
    if whom is not None:
        said = f"{said} It stood in for {whom.capitalize()}."
    return said


def agent_line(grill: Grill, *, cut: bool) -> str:
    """One agent's line: its name and seat, then what came of its grilling."""
    said = "still reads the code."
    if grill.failed is not None:
        said = f"failed: {grill.failed}"
    elif grill.ended is not None:
        said = ended_line(grill)
    elif cut:
        said = f"did not end within {MINUTES} minutes, so its obstacles are not here."
    name = grill.name.capitalize()
    return f"{name} ({grill.seat}) {said}"


def checks_of(found: Grilling, *, changed: bool) -> tuple[str, ...]:
    """The lines above the obstacles: one agent alone, each agent's line, and the line that
    the criteria changed after the grilling."""
    lines = [ALONE] if len(found.grills) == 1 else []
    cut = found.cut is not None
    lines.extend(agent_line(grill, cut=cut) for grill in found.grills)
    if changed:
        lines.append(BEFORE)
    return tuple(lines)


def view_of(grill: Grill) -> tuple[str, ...]:
    """An agent's short view of how the work can be built, each line marked as its guess."""
    name = grill.name.capitalize()
    return tuple(f"{name}'s guess: {line}" for line in grill.view)


def told(task: Task, marks: Marks | None) -> Told:
    """The grilling of `task` as its readers show it; `marks` are those of the criteria they
    show (their mark and their load), and when they are not the ones it read, a line says
    so."""
    found = task.criteria.grilling
    if found is None:
        return Told(task=task.slug)
    merged = grilled.merged(found)
    view = (line for grill in found.grills for line in view_of(grill))
    changed = marks is not None and marks != (found.digest, found.load)
    return Told(
        task=task.slug,
        holds=grilling.holds(task),
        checks=checks_of(found, changed=changed),
        obstacles=tuple(map(grilled.line_of, merged)),
        view=tuple(view),
        merged=merged,
        grilling=found,
    )


def approved_marks(task: Task) -> Marks | None:
    """The marks of the criteria of the task's newest approval, or None before one."""
    approvals = task.criteria.approvals
    if not approvals:
        return None
    newest = approvals[-1]
    return newest.digest, newest.load
