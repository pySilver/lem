"""`POST /HOST/WORKSPACE/tasks/SLUG/seen`: the owner's Seen of a careful change that the merge
agent merged, from its row of Waits for you or from the merge review on the task's Overview: the
same write as `lem task seen SLUG`, from where he pressed it (`app/tasks/seen.py`).
"""

from typing import TYPE_CHECKING

from lem.app.tasks import seen
from lem.board.acts import acting
from lem.board.acts.asked import refused
from lem.board.acts.notes import Note
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from starlette.requests import Request
    from starlette.responses import Response

    from lem.board.acts.asked import Asked

ACT = seen.ACT
DONE = "Seen: what merged no longer waits for you."
BEFORE = "You saw it before: nothing of it waits for you."


def saw(asked: Asked) -> Note:
    """Write his Seen, and its note."""
    try:
        done = seen.seen(asked.checkout, asked.slug, via=asked.asker.via)
    except Refusal as refusal:
        return refused(ACT, asked.slug, refusal)
    said = BEFORE if done.already else DONE
    return Note(task=asked.slug, act=ACT, state="done", said=said)


async def endpoint(request: Request) -> Response:
    """Write his Seen, and go to the task's page with the note."""
    return await acting.on_task(request, saw)
