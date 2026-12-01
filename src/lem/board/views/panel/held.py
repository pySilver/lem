"""Where the owner answers his own wait (`board_model.answer_of` on `main`, its branches of the
interview, the skip of the read and the criteria): in the task's session at the Mac, or in its
thread in his Inbox."""

from typing import TYPE_CHECKING

from lem.board.views import words
from lem.model.criteria import waits
from lem.model.owner import turns

if TYPE_CHECKING:
    from lem.records.holds import OwnerHold
    from lem.records.task import Task

ELSEWHERE = "or in its thread in your Inbox"
SKIP = (
    "Lem asks whether to skip the personas’ read of the criteria, since each "
    f"names only you. Answer y or n in the task’s session, {ELSEWHERE}."
)
INTERVIEW = (
    "The interview runs in the task’s session. Answer its questions there, and "
    "approve the criteria at its end."
)
FAST = (
    "The one criterion of a request someone else wrote waits for your yes. "
    f"Answer y or n in the task’s session, {ELSEWHERE}. "
    "No needs your words: what the criterion should say."
)


def answer(task: Task, hold: OwnerHold) -> str:
    """Where he answers the wait `hold` of the task."""
    if hold.on == "skip-read":
        return SKIP
    if hold.on == "interview" and turns.asked(task) is None:
        return INTERVIEW
    if hold.on == "interview":
        return (
            "The criteria wait for your yes in the task’s session. Approve or change "
            f"them there, {ELSEWHERE}."
        )
    if hold.on == "criteria":
        return criteria(task, hold)
    shown = words.said(hold.line)
    return (
        f"It waits on what its state says: “{shown}”. "
        "The task’s session says what to do."
    )


def criteria(task: Task, hold: OwnerHold) -> str:
    """Where he answers the criteria that wait for his yes: the fast track's one criterion
    of a request someone else wrote, a change from his note, a read no persona answered, or
    the criteria with the personas' read."""
    shape = task.shape
    if shape is not None and shape.someone_else and task.criteria.size == "small":
        return FAST
    if hold.line == waits.CHANGED:
        return (
            "The criteria changed from your note, and wait for your yes again, each "
            "changed one with its text before beside it. Approve or change them in the "
            f"task’s session, {ELSEWHERE}."
        )
    reads = task.criteria.reads
    if reads and not reads[-1].answered:
        return (
            "No persona answered the read of the acceptance criteria. "
            f"Approve or change them in the task’s session, {ELSEWHERE}."
        )
    return (
        "The acceptance criteria, with the personas’ read on top, wait in the "
        f"task’s session. Approve or change them there, {ELSEWHERE}."
    )
