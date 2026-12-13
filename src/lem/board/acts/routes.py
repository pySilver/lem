"""The owner's one act from the board (`surfaces.md` B): on a task, go to its session, opened first
when none carries it (`session.py`); on a line of an open that waits for him, bring up the session
that asks it (`line.py`)."""

from starlette.routing import Route

from lem.board.acts import line, session

ROUTES = (
    Route(
        "/{host}/{workspace}/tasks/{slug}/session",
        session.endpoint,
        methods=("POST",),
        name="session",
    ),
    Route(
        "/{host}/{workspace}/lines/{session}/session",
        line.endpoint,
        methods=("POST",),
        name="line-session",
    ),
)
