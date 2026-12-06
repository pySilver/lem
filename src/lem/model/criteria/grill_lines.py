"""The grilling as its readers show it: Lem's own line for each agent (how many obstacles, or
failed), the line that one agent grilled alone, the line that the criteria changed after the
grilling, and the block of what the agents wrote (`grill_block.py`) (`lem criteria grilled`).

No line of Lem's holds a word of an agent or of a setting: an agent is named by the last word of
its model, which holds letters and digits only, and its number; its seat and why it failed (an
agent that did not end in time is one) are in the block. A failed agent's obstacles are never
counted as none: only an agent that ended says "no obstacle".
"""

from typing import TYPE_CHECKING

from lem.model.criteria import grill_block, grilling, rewrites
from lem.records.base import Frozen
from lem.records.grilling import Grilling

if TYPE_CHECKING:
    from lem.records.grilling import Grill
    from lem.records.task import Task

ALONE = "One agent alone grilled the criteria: this machine has no second seat for it."
BEFORE = "These obstacles are of the criteria before the change: nobody grilled the new text."
NOBODY = "No agent on this machine could check the criteria against the code."

# The mark of a set of criteria as an approval keeps it, and their load.
type Marks = tuple[str, str | None]


class Told(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """What `lem criteria grilled` gives: whether the grilling still holds the owner's page,
    Lem's lines, the fenced block of what the agents wrote, and the grilling as its record
    keeps it; nothing when no grilling is on record."""

    task: str
    holds: bool = False
    checks: tuple[str, ...] = ()
    block: str | None = None
    grilling: Grilling | None = None


def ended_line(grill: Grill, found: Grilling) -> str:
    """What came of an agent that ended: how many obstacles it named, and whom it stood in
    for."""
    count = len(grill.obstacles)
    named = "no obstacle"
    if count:
        named = f"{count} obstacle" if count == 1 else f"{count} obstacles"
    said = f"read the criteria against the code: {named}."
    whom = [one for one in found.grills if one.number == grill.stood_in_for]
    if whom:
        said = f"{said} It stood in for {named_of(whom[0])}."
    return said


def named_of(grill: Grill) -> str:
    """An agent as Lem's lines name it: "Fable (1)"."""
    name = grill.name.capitalize()
    return f"{name} ({grill.number})"


def agent_line(grill: Grill, found: Grilling) -> str:
    """One agent's line: its name and number, then what came of its grilling."""
    said = "still reads the code."
    if grill.failed is not None:
        said = "failed; why is in the block below."
    elif grill.ended is not None:
        said = ended_line(grill, found)
    return f"{named_of(grill)} {said}"


def checks_of(found: Grilling, *, changed: bool) -> tuple[str, ...]:
    """Lem's lines: one agent alone, each agent's line, and the line that the criteria
    changed after the grilling."""
    lines = [ALONE] if len(found.grills) == 1 else []
    lines.extend(agent_line(grill, found) for grill in found.grills)
    if changed:
        lines.append(BEFORE)
    return tuple(lines)


def told(task: Task, marks: Marks | None) -> Told:
    """The grilling of `task` as its readers show it; `marks` are those of the criteria they
    show (their mark and their load), and when they are not the ones it read, a line says
    so."""
    found = task.criteria.grilling
    if found is None:
        return Told(task=task.slug)
    changed = marks is not None and marks != (found.digest, found.load)
    return Told(
        task=task.slug,
        holds=grilling.holds(task),
        checks=checks_of(found, changed=changed),
        block=grill_block.block_of(found),
        grilling=found,
    )


def approved_marks(task: Task) -> Marks | None:
    """The marks of the criteria of the task's newest approval, or None before one; the
    grilling's own when they differ from its text only by a persona's rewrite
    (`rewrites.grilled`)."""
    approvals = task.criteria.approvals
    if not approvals:
        return None
    newest = approvals[-1]
    marks = (newest.digest, newest.load)
    return rewrites.grilled(task, marks, newest.size, newest.criteria)
