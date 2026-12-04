"""The criteria that wait for the owner's yes, above their question in the task's Inbox thread:
the text of `criteria.md` in the task's folder as the task's session wrote it, so that he says yes
to what he reads (the fast track's one criterion with its case, or the standard track's set).

The text stands in the message as its own Markdown, whole, which the Inbox draws: its headings,
its lists and its `mermaid` charts. Only a line whose text after any spaces starts with `:::`
changes, by a backslash before its first colon (`unblocked`), since the Inbox opens a block on
such a line at any indent, for any name, and the block would run to Lem's own closing `:::` and
swallow Lem's question; every other line stays as it is, a `- [ ]` line too, which is a choice
only inside a block. Lem's check of open fences, where the session's command takes `criteria.md`
(`model/criteria/inbox_fences.py`), keeps a fence of the criteria from covering the question.

The message attaches a copy of the same text, with the same lines changed, at
`inbox/QID/criteria.md` of the task's folder, QID the last part of the id of the criteria's
question it asks (`hold_question.asked_id`): the Inbox reads question blocks out of an attached
Markdown file too, so the copy opens none, and line 14 of the copy is line 14 of `criteria.md`.
A note on it comes back under the copy's path alone, which names the question it was put on.

The grilling of the criteria comes after them: Lem's own lines, then what the agents wrote, as
Markdown under each agent's line, through the same change of a `:::` line.
"""

import re
from typing import TYPE_CHECKING

from lem.app.criteria import grilled
from lem.app.criteria.where import NAME
from lem.kernel import files
from lem.model.criteria import grill_block, grill_lines
from lem.model.owner import hold_question
from lem.records.base import Frozen

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.grilling import Grill, Grilling, Obstacle
    from lem.records.task import Task

# The folder of the task's folder that holds the copy of each question's criteria.
FOLDER = "inbox"
# A line whose text after any spaces starts with `:::`, which opens a block of the Inbox at any
# indent (Plannotator 0.29.17, `DIRECTIVE_OPEN_RE` of `packages/core/question-block.ts`); its
# trim takes a byte order mark as a space too.
OPENS = re.compile(r"^((?:[^\S\n]|\ufeff)*):::", re.MULTILINE)
# The same line with a backslash before its first colon: Markdown draws `\:::` as `:::`.
UNBLOCKED = r"\1\\:::"
LINE = "\n"


class Shown(Frozen, frozen=True, kw_only=True):
    """The criteria as the message shows them, the path of the copy it attaches, and their
    grilling; the copy None when the criteria wait for nothing, the text and the copy None
    when `criteria.md` does not read."""

    text: str | None = None
    copy: str | None = None
    grilled: str | None = None


def unblocked(text: str) -> str:
    """`text` with a backslash before the first colon of each line that would open a block of
    the Inbox, at the line's own indent, and every other line as it is, in the same order."""
    return OPENS.sub(UNBLOCKED, text)


def shown(text: str | None, folder: Path, task: Task) -> Shown:
    """The criteria of `text`, the whole of `criteria.md` of the task's folder `folder` from one
    read with no strip, as the question of `task` shows them, with their grilling; the copy
    written when the criteria wait for his yes. A text of blank lines only shows nothing."""
    said = grilled_of(folder, task)
    if text is None or not text.strip():
        return Shown(grilled=said)
    changed = unblocked(text)
    asked = hold_question.asked_id(task)
    if asked is None:
        return Shown(text=changed, grilled=said)
    path = folder / FOLDER / asked / NAME
    path.parent.mkdir(parents=True, exist_ok=True)
    files.write_whole(path, changed.encode())
    return Shown(text=changed, copy=str(path), grilled=said)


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
