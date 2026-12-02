"""Which card is the criteria page that a pick by time may approve (`pick_criteria.py`): a card
asked before the owner's yes, the newest of a task whose criteria wait for his yes with no No of
his on record, in his turn, of no night (whose own session approves without him), asked after a
read of the personas that passed: it ended, someone answered, nobody was confused, the two
families agreed, and no change of his came after it. The waiter checks that the read read the
text of `criteria.md` as it is (`app/criteria/by_time.py`).
"""

from typing import TYPE_CHECKING

from lem.model.criteria import waits
from lem.model.owner import turns

if TYPE_CHECKING:
    from lem.model.owner.looks import Look
    from lem.records.approvals import PersonaRead
    from lem.records.questions import Question
    from lem.records.record import Record
    from lem.records.task import Task


def passed(task: Task) -> PersonaRead | None:
    """The newest read of the criteria when it passed: ended, answered, with no criterion
    flagged, no split between the families, and no change of his notes after it; else
    None."""
    reads = [read for read in task.criteria.reads if read.digest is not None]
    last = reads[-1] if reads else None
    if last is None or last.ended is None or last.answered == 0:
        return None
    doubt = last.flagged or last.split
    changed = last.changes != len(task.criteria.changed)
    return None if doubt or changed else last


def page(record: Record, asked: Question) -> bool:
    """Whether the open card `asked` is the criteria page that a pick by time may approve:
    asked before his yes, after a read that passed, while the task's criteria wait for his
    yes in his turn, with no No of his on record, and of no night."""
    task = record.task
    return open_before_yes(asked) and waiting(task) and after_read(task, asked)


def shown(look: Look) -> Question | None:
    """The newest card of the task's live session, or None."""
    session = look.session
    if session is None or not session.live:
        return None
    cards = [one for one in look.record.task.questions if one.id in session.cards]
    return max(cards, key=lambda one: one.asked) if cards else None


def open_before_yes(asked: Question) -> bool:
    """Whether `asked` is an open card asked before his yes: it keeps no line of what waits."""
    return asked.topic == "card" and asked.meanwhile is None and asked.answer is None


def waiting(task: Task) -> bool:
    """Whether the criteria of a task that is no night's wait for his yes in his turn, with no
    No of his on record."""
    held = waits.hold_of(task) is not None
    said_no = waits.said_no(task) is not None
    return held and not said_no and task.night is None and turns.his_turn(task)


def after_read(task: Task, asked: Question) -> bool:
    """Whether `asked` was asked after a read that passed."""
    read = passed(task)
    ended = None if read is None else read.ended
    return ended is not None and asked.asked >= ended
