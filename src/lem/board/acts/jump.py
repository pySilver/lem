"""A session as the board names it, for a jump to it: the session that carries a task of the
workspace (`log.carrier`), or the session that asks a line of an open of the workspace
(`store/open_lines.py`), which `peers/origin.py` tells a joined board, and the JSON answer of a
jump, which the open of a session (`session.py`), the jump to the session of a line (`line.py`)
and the jump to a joined machine's session (`peers/jump.py`) give: `{"done": true, "said": ...}`
or `{"done": false, "said": ...}`, which the page shows beside what was clicked. Through the
tailnet door there is no jump, as the phone is not this Mac.
"""

from typing import TYPE_CHECKING

from starlette.responses import JSONResponse

from lem.app.sessions import log
from lem.store import open_lines, places, survey

if TYPE_CHECKING:
    from http import HTTPStatus

    from lem.records.record import Record


DOOR = "The jump to a session is for a page on this Mac: the phone has no agterm."
NONE = "That is no session of this workspace: no task's, and none that asks a line of an open."


def answered(said: str, status: HTTPStatus, *, done: bool) -> JSONResponse:
    """The answer the page reads: whether it was done, and the line."""
    return JSONResponse({"done": done, "said": said}, status_code=status)


def named(space: places.Workspace, session: str) -> str | None:
    """The session that carries a task of the workspace, else the one that asks a line of an
    open of it, and that `session` names, as Lem keeps its id, or None; a session no readable
    task and no line names is refused while a record does not read, since that task may be the
    one (decision 30)."""
    records, unread = survey.records(space.state)
    kept = opened_last(space, records, session) or lined(space, session)
    if kept is None:
        survey.require_complete(survey.warnings(space.state, unread))
    return kept


def lined(space: places.Workspace, session: str) -> str | None:
    """The session that asks a line of an open of the workspace and that `session` names, as
    its file keeps its id, or None; a file that does not read names none."""
    panes = open_lines.every(space.state).panes
    ids = (pane.session for pane in panes)
    return next((kept for kept in ids if log.same(kept, session)), None)


def opened_last(
    space: places.Workspace, records: tuple[Record, ...], session: str
) -> str | None:
    """The session of `records` that carries its task (`log.carrier`) and that `session`
    names, as Lem keeps its id: the owner's own session after its here shape is no task's."""
    folders = (places.task_folder(space.state, record.task.slug) for record in records)
    opens = (log.carrier(log.read(folder)) for folder in folders)
    ids = (one.session for one in opens if one is not None)
    return next((kept for kept in ids if log.same(kept, session)), None)
