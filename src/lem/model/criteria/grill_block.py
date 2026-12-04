"""What the agents of a grilling wrote, as the owner's page at the Mac, the lead and the pull
request show it: each agent's own list under that agent's name, number and seat, its obstacles,
then its short view as its guess, then why it failed, in one block of literal text
(`literal.fenced`), so that no word of an agent or of a setting is read as Markdown, a link, a
picture, HTML or a line of Lem's (`stages/interview.md`, step 6). His Inbox draws the same words
as Markdown, each line that would open a block of the Inbox changed (`model/criteria/unblocked.py`).
Lem's own lines about the agents stand outside the block (`grill_lines.py`) and hold no word of
theirs.
"""

from typing import TYPE_CHECKING

from lem.model.criteria.literal import fenced

if TYPE_CHECKING:
    from lem.records.grilling import Grill, Grilling, Obstacle

TAG = "text"
INDENT = "  "


def touched(obstacle: Obstacle) -> str:
    """The criteria and the load an obstacle touches, in words: "Criterion 2", "Criteria 1,
    3", "The load", "Criterion 2 and the load"."""
    numbers = ", ".join(map(str, obstacle.criteria))
    noun = "Criteria" if len(obstacle.criteria) > 1 else "Criterion"
    said = f"{noun} {numbers}" if numbers else ""
    if obstacle.load:
        said = f"{said} and the load" if said else "The load"
    return said


def obstacle_line(obstacle: Obstacle) -> str:
    """One obstacle: what it touches, its place, and what it means."""
    where = f"at {obstacle.place}"
    return f"{INDENT}{touched(obstacle)}, {where}: {obstacle.means}"


def lines_of(grill: Grill) -> list[str]:
    """One agent's own list: its name and seat, its obstacles, its view, why it failed; none
    when it wrote nothing."""
    lines = [obstacle_line(obstacle) for obstacle in grill.obstacles]
    lines.extend(f"{INDENT}Guess: {line}" for line in grill.view)
    if grill.failed is not None:
        lines.append(f"{INDENT}Failed: {grill.failed}")
    if not lines:
        return []
    name = grill.name.capitalize()
    return [f"{name} ({grill.number}), {grill.seat}", *lines]


def block_of(grilling: Grilling) -> str | None:
    """The block of what the agents wrote, fenced as literal text; None when they wrote
    nothing."""
    lines = [line for grill in grilling.grills for line in lines_of(grill)]
    return fenced("\n".join(lines), TAG) if lines else None
