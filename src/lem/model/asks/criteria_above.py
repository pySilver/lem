"""The parts of the criteria's ask above the criteria, in their order (the owner's rulings of
2026-11-17 and 2026-12-02 put them on his one criteria page, in his Inbox as at the Mac): his note
when the criteria are asked again after his No; the one line of the personas' read, or of its
skip; the session's own part; the change's pairs and loads; and his directions.

Lem writes each part it reads from the record (`criteria_said.py`, `criteria_pairs.py`) and the
directions of the task's `directions.md`. The session's part is its read of the personas'
answers: their result in one line with a split between the model families said first, and each
criterion a persona flagged with the answers that flagged it quoted beside it. While the newest
read of this text flagged a criterion or split, the ask is refused without that part: the counts
alone do not say which criterion, nor why.
"""

import re
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.asks import criteria_pairs, criteria_said
from lem.model.criteria import skip

if TYPE_CHECKING:
    from lem.records.approvals import PersonaRead
    from lem.records.task import Task

DIRECTIONS = "## The owner's directions"
FIRST_HEADING = re.compile(r"# \S")


def doubted(task: Task) -> PersonaRead | None:
    """The newest read of this text when it flagged a criterion or the families split, or
    None: the read whose doubt the session's part says."""
    read = criteria_said.newest(task)
    if task.criteria.skip == skip.SKIPPED or read is None:
        return None
    if len(task.criteria.changed) > read.changes:
        return None
    return read if read.flagged or read.split else None


def refused(task: Task, session: str | None) -> Refusal | None:
    """Why the criteria's ask of `task` may not go with the session's part `session`: the
    newest read of this text flagged a criterion or split, and the part is absent or blank."""
    read = doubted(task)
    if read is None or (session and session.strip()):
        return None
    split = ", and the model families split" if read.split else ""
    return Refusal(
        "personas-part",
        f"the personas flagged {read.flagged} of {read.criteria} criteria of {task.slug}"
        f"{split}: the owner's criteria ask needs the session's part with their result",
        "write the personas' result in one line, a split between the families first, then "
        "each flagged criterion as written with the answers that flagged it quoted beside it, "
        f"as Markdown with no ::: line, and run lem ask put {task.slug} --criteria --above FILE",
    )


def directions_of(text: str | None) -> str | None:
    """His directions under a heading: a first heading of the file becomes a second one, and
    a file with none gets Lem's; None when the file is absent or blank."""
    if text is None or not text.strip():
        return None
    body = text.strip("\n")
    if FIRST_HEADING.match(body):
        return f"#{body}"
    return f"{DIRECTIONS}\n\n{body}"


def above_of(
    task: Task, text: str, session: str | None, directions: str | None
) -> str | None:
    """The parts above the criteria `text` of `task`, each a paragraph or more, in their
    order; None when there is none."""
    parts = (
        criteria_said.note_of(task),
        criteria_said.read_line(task),
        session.strip("\n") if session else None,
        criteria_pairs.change_of(task, text),
        directions_of(directions),
    )
    return "\n\n".join(part for part in parts if part) or None
