"""The owner's answer on record on a task's Overview (`board_task.answered_card` and
`answers.took_effect` on `main`): his No to the criteria's wait, when and from where, and his note,
until the task's session takes it."""

from typing import TYPE_CHECKING

from lem.board.inputs.task.overview import Answered
from lem.board.views.panel.common import stamp
from lem.model.owner import hold_question

if TYPE_CHECKING:
    from lem.board.views.world import Seen, World


def answered(world: World, seen: Seen) -> Answered | None:
    """His answer that the task's session has not taken yet, or None."""
    asked = hold_question.pending_answer(seen.record.task)
    made = asked.answer if asked else None
    if asked is None or made is None:
        return None
    where = ", in the task’s session" if made.source == "session" else ""
    at = stamp(world, made.at)
    took = f"You picked {made.label} on “{asked.question}” at {at}{where}."
    return Answered(took=took, note=made.note)
