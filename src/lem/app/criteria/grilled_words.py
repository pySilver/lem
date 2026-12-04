"""The grilling of a task's criteria as Markdown for the owner, after the criteria: Lem's own
lines, each a paragraph, then what each agent wrote, its name, number and seat, then one item for
each obstacle and each line of its guess, each line that would open a block of the Inbox changed
(`model/criteria/unblocked.py`). The Inbox's message of the release before
(`addons/inbox/criteria.py`) and the criteria's ask (`lem ask put --criteria`) both show it.
"""

from typing import TYPE_CHECKING

from lem.app.criteria import grilled
from lem.model.criteria import grill_block, grill_lines
from lem.model.criteria.unblocked import unblocked

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.grilling import Grill, Grilling, Obstacle
    from lem.records.task import Task

LINE = "\n"


def grilled_of(folder: Path, task: Task) -> str | None:
    """The grilling of the criteria of `task`, whose folder is `folder`: Lem's lines, each a
    paragraph, then what the agents wrote as Markdown; None with no grilling."""
    told = grilled.told_in(task, folder)
    words = None if told.grilling is None else words_of(told.grilling)
    parts = (*told.checks, words)
    return unblocked("\n\n".join(filter(None, parts))) or None


def words_of(grilling: Grilling) -> str | None:
    """What the agents wrote: for each agent with words, its line, then its list; None when
    they wrote nothing."""
    parts = [agent_words(grill) for grill in grilling.grills]
    return "\n\n".join(filter(None, parts)) or None


def agent_words(grill: Grill) -> str | None:
    """One agent's words: its name, number and seat, then one item for each obstacle, each
    line of its guess and why it failed; None when it wrote nothing."""
    listed = [obstacle_item(obstacle) for obstacle in grill.obstacles]
    listed.extend(f"- Guess: {line}" for line in grill.view)
    if grill.failed is not None:
        listed.append(f"- Failed: {grill.failed}")
    if not listed:
        return None
    head = f"{grill_lines.named_of(grill)}, {grill.seat}"
    return LINE.join((head, "", *listed))


def obstacle_item(obstacle: Obstacle) -> str:
    """One obstacle as an item: what it touches, its place in a code span, what it means."""
    touched = grill_block.touched(obstacle)
    return f"- {touched}, at `{obstacle.place}`: {obstacle.means}"
