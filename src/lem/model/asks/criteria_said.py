"""What the criteria's ask says above the criteria that Lem reads from the task's record (the
owner's rulings of 2026-11-17, "His yes comes on one page after the personas' read", and of
2026-12-02, "His criteria page says so in one line"): his note when the criteria are asked again
after his No, and the one line of the personas' read, or of its skip.

The read's line gives the newest read that ended, with the counts the landing reads: who
answered, in which model families, the criteria flagged, a split of the families, and who gave
no answer. A read that ended before a change from his note is of the text before it: the line
says so, since nobody reads the new text again, and the pull request says that the criteria
changed after their read. Which answers flagged which criterion is the session's own part
(`criteria_above.py`).
"""

from typing import TYPE_CHECKING

from lem.model.criteria import skip, waits

if TYPE_CHECKING:
    from lem.records.approvals import PersonaRead
    from lem.records.task import Task

# The holds under which the criteria are asked again after his No.
AGAIN = (waits.CHANGED, waits.UNCHANGED)
NOTE = "The owner's note:"
BEFORE = (
    "The personas read these criteria before the owner's note changed them: {0}. Nobody "
    "reads this text again, and the pull request says that the criteria changed after "
    "their read."
)


def quoted(text: str) -> str:
    """`text` as a quote of Markdown, each line of it."""
    lines = text.strip().split("\n")
    return "\n".join(f"> {line}".rstrip() for line in lines)


def last_no(task: Task) -> str | None:
    """The note of his newest No to a wait of the criteria, or None."""
    asked = [one for one in task.questions if one.topic == waits.TOPIC]
    said = [one.answer for one in asked if one.answer is not None]
    nos = [one.note for one in said if one.option == waits.SAID_NO]
    return nos[-1] if nos else None


def note_of(task: Task) -> str | None:
    """His note, quoted, while the criteria wait for his yes again after his No: the note the
    change came from, or after `--unchanged` the note of his No; None otherwise."""
    hold = waits.hold_of(task)
    if hold is None or hold.line not in AGAIN:
        return None
    change = task.criteria.change
    words = last_no(task)
    if hold.line == waits.CHANGED and change is not None:
        words = change.words
    return f"{NOTE}\n\n{quoted(words)}" if words else None


def newest(task: Task) -> PersonaRead | None:
    """The newest read of the criteria that ended, or None."""
    ended = [read for read in task.criteria.reads if read.ended is not None]
    return ended[-1] if ended else None


def doubts_of(read: PersonaRead) -> str:
    """The criteria a read flagged, or none, and a split of the families."""
    flagged = f"{read.flagged} of {read.criteria} criteria flagged"
    if not read.flagged:
        flagged = "no criterion flagged"
    split = "; the model families split" if read.split else ""
    return f"{flagged}{split}"


def found_of(read: PersonaRead) -> str:
    """What a read found: who answered and in which families, the criteria flagged, a split
    of the families, and each persona that gave no answer."""
    silents = [f"; no answer from {one.name} ({one.why})" for one in read.silent]
    silent = "".join(silents)
    if not read.answered:
        return f"none of the {read.asked} personas asked answered{silent}"
    families = ", ".join(read.families)
    asked = f"{read.answered} of {read.asked} personas answered ({families})"
    return f"{asked}; {doubts_of(read)}{silent}"


def read_line(task: Task) -> str | None:
    """The one line of the read: the skip's line, the newest read's result, or that the read
    was of the text before a change; None with no read and no skip."""
    said = skip.told(task.criteria)
    read = newest(task)
    if said is not None or read is None:
        return said
    if len(task.criteria.changed) > read.changes:
        return BEFORE.format(found_of(read))
    return f"The personas read these criteria: {found_of(read)}."
