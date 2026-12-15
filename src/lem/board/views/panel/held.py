"""Where the owner answers his own wait (`board_model.answer_of` on `main`, its branches of the
interview and the criteria), in its one place, as the write of its ask or its hold kept it
(`model/asks/place_kept.py`; `docs/plans/2026-12-05-one-question-one-place.md`): in a talk, the
task's session alone for a line or the criteria; else the task's thread in his Inbox, a talk's page
too, where his words typed in the session are the one exception, but for a version of the mockup,
which he answers only on its card there (`place_kept.on_card`). A word of his said after that
write moves nothing."""

from typing import TYPE_CHECKING

from lem.board.views import words
from lem.model.asks import place_kept
from lem.model.criteria import waits
from lem.model.owner import turns

if TYPE_CHECKING:
    from lem.records.holds import OwnerHold
    from lem.records.task import Task

IN_SESSION = "in the task’s session"
IN_INBOX = "in its thread in your Inbox, or type your answer in the task’s session"
INTERVIEW = (
    "The interview runs in the task’s session. Answer its questions there, and "
    "approve the criteria at its end."
)
INTERVIEW_INBOX = (
    "The interview’s questions wait in the task’s thread in your Inbox. Answer them there, "
    "or type your answer in the task’s session."
)
# A version of the mockup that waits under the interview's hold: he answers it on its card alone.
ON_CARD = (
    "A version of the mockup waits on its card in the task’s thread in your Inbox. "
    "Answer it there, on the card."
)
FAST = (
    "The one criterion of a request someone else wrote waits for your yes. "
    "Answer y or n {where}. "
    "No needs your words: what the criterion should say."
)


def where_of(task: Task) -> str:
    """The one place of the wait's question, as a sentence ends with it: the task's session
    for a line or the criteria of a talk, else the task's thread in his Inbox, with his words
    typed in the session."""
    return IN_SESSION if place_kept.in_session(task) else IN_INBOX


def answer(task: Task, hold: OwnerHold) -> str:
    """Where he answers the wait `hold` of the task."""
    if hold.on == "interview" and turns.asked(task) is None:
        if place_kept.on_card(task):
            return ON_CARD
        return INTERVIEW if place_kept.in_session(task) else INTERVIEW_INBOX
    if hold.on == "interview":
        return (
            f"The criteria wait for your yes. Approve or change them {where_of(task)}."
        )
    if hold.on == "criteria":
        return criteria(task, hold, where_of(task))
    shown = words.said(hold.line)
    return (
        f"It waits on what its state says: “{shown}”. "
        "The task’s session says what to do."
    )


def criteria(task: Task, hold: OwnerHold, where: str) -> str:
    """Where he answers the criteria that wait for his yes, `where` their one place: the fast
    track's one criterion of a request someone else wrote, a change from his note, a read no
    persona answered, or the criteria with the personas' read."""
    shape = task.shape
    if shape is not None and shape.someone_else and task.criteria.size == "small":
        return FAST.format(where=where)
    if hold.line == waits.CHANGED:
        return (
            "The criteria changed from your note, and wait for your yes again, each "
            "changed one with its text before beside it. Approve or change them "
            f"{where}."
        )
    reads = task.criteria.reads
    if reads and not reads[-1].answered:
        return (
            "No persona answered the read of the acceptance criteria. "
            f"Approve or change them {where}."
        )
    return (
        "The acceptance criteria, with the personas’ read on top, wait for your yes. "
        f"Approve or change them {where}."
    )
