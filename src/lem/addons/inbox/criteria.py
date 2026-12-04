"""The criteria that wait for the owner's yes, above their question in the task's Inbox thread:
the text of `criteria.md` in the task's folder as the task's session wrote it, so that he says yes
to what he reads (the fast track's one criterion with its case, or the standard track's set).

The text stands in the message as its own Markdown, whole, which the Inbox draws: its headings,
its lists and its `mermaid` charts. Only a line whose text after any spaces starts with `:::`
changes (`model/criteria/unblocked.py`), so that no line of the criteria opens a block of the
Inbox; the criteria's ask of `lem ask put --criteria` takes them through the same change and the
same grilling (`app/criteria/grilled_words.py`).

The message attaches a copy of the same text, with the same lines changed, at
`inbox/QID/criteria.md` of the task's folder, QID the last part of the id of the criteria's
question it asks (`hold_question.asked_id`): the Inbox reads question blocks out of an attached
Markdown file too, so the copy opens none, and line 14 of the copy is line 14 of `criteria.md`.
A note on it comes back under the copy's path alone, which names the question it was put on.

The grilling of the criteria comes after them: Lem's own lines, then what the agents wrote, as
Markdown under each agent's line, through the same change of a `:::` line.
"""

from typing import TYPE_CHECKING

from lem.app.criteria.grilled_words import grilled_of
from lem.app.criteria.where import NAME
from lem.kernel import files
from lem.model.criteria.unblocked import unblocked
from lem.model.owner import hold_question
from lem.records.base import Frozen

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.task import Task

# The folder of the task's folder that holds the copy of each question's criteria.
FOLDER = "inbox"


class Shown(Frozen, frozen=True, kw_only=True):
    """The criteria as the message shows them, the path of the copy it attaches, and their
    grilling; the copy None when the criteria wait for nothing, the text and the copy None
    when `criteria.md` does not read."""

    text: str | None = None
    copy: str | None = None
    grilled: str | None = None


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
