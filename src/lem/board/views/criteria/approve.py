"""The criteria that wait for the owner's yes, first on the tab (`board_task.approve_card` on
`main`): as the task's session wrote them (`criteria.md` of its folder), with the personas' read
in one line, the change from his note above them, and where he answers under them: their one
place as the write of their ask kept it (`model/asks/place_kept.py`), the task's session in a
talk, else the task's thread in his Inbox, where his words typed in the session are the one
exception. It is there
while a row of what waits for him is the criteria's (`owed.py`), and, once his answer is on
record, it says so until the task's session takes it.
"""

from typing import TYPE_CHECKING

from lem.board.inputs.task.criteria import Approve
from lem.board.views import owed
from lem.board.views.criteria import asking, reading
from lem.board.views.criteria.change import change_of
from lem.board.views.criteria.sheet import written
from lem.model.asks import place_kept
from lem.model.criteria import waits
from lem.model.owner import answers

if TYPE_CHECKING:
    from lem.board.views.world import Seen, World

UNWRITTEN = (
    "The task’s session writes them to criteria.md in the task directory, and the board "
    "shows them here then. Until then, approve them in the task’s session."
)
IN_SESSION = "Approve them, or say what to change, in the task’s session at the Mac."
IN_INBOX = (
    "Approve them, or say what to change, in the task’s thread in your Inbox, or type your "
    "answer in the task’s session at the Mac."
)


def approve(world: World, seen: Seen) -> Approve | None:
    """The card of the criteria's wait, or None while they wait for no yes of his."""
    task = seen.record.task
    hold = waits.hold_of(task)
    if hold is None:
        return None
    question = waits.question_of(task)
    if answers.answered_hold(task, hold) and question is not None:
        return card(world, seen, took=asking.took_of(world, question))
    rows = owed.of_task(world, task.slug)
    if not any(row.kind == "criteria" for row in rows):
        return None
    return card(world, seen)


def card(world: World, seen: Seen, took: str | None = None) -> Approve:
    """The card, with his answer on record, or where he answers."""
    task = seen.record.task
    text = seen.text(asking.WAITING)
    return Approve(
        label="Approve the criterion" if asking.fast(task) else "Approve the criteria",
        head="The criteria wait for your yes",
        read=reading.read_line(task),
        change=None if text is None else change_of(task),
        criteria=written(world, seen, text),
        took=took,
        words=words_of(text, took=took, talk=place_kept.in_session(task, seen.busy)),
    )


def words_of(text: str | None, *, took: str | None, talk: bool) -> str | None:
    """Where the owner approves them, until his answer is on record: in the task's session
    in a talk, else in its thread in his Inbox."""
    if took is not None:
        return None
    if text is None:
        return UNWRITTEN
    return IN_SESSION if talk else IN_INBOX
