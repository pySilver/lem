"""What the criteria's ask says that Lem reads from the task's record (the owner's rulings of
2026-11-17, "His yes comes on one page after the personas' read", and of 2026-12-02, "His
criteria page says so in one line"): his note, inside the question, when the criteria are asked
again after his No, and the one line of the personas' read, or of its skip, under the question.

The read's line, in plain words, is `read_words.py`'s.
"""

from typing import TYPE_CHECKING

from lem.model.criteria import waits

if TYPE_CHECKING:
    from lem.records.approvals import PersonaRead
    from lem.records.task import Task

# The holds under which the criteria are asked again after his No.
AGAIN = (waits.CHANGED, waits.UNCHANGED)
NOTE = "The owner's note:"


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
