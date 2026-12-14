"""The owner's acts from the board (`surfaces.md` B): on a task, go to its session, opened first
when none carries it (`session.py`); on a line of an open that waits for him, bring up the session
that asks it (`line.py`); and the update of Lem to a newer release on his confirm (`update.py`),
under this board's own addresses."""

from starlette.routing import Route

from lem.board.acts import line, session, update

GET = ("GET",)
POST = ("POST",)

ROUTES = (
    Route(
        "/{host}/{workspace}/tasks/{slug}/session",
        session.endpoint,
        methods=POST,
        name="session",
    ),
    Route(
        "/{host}/{workspace}/lines/{session}/session",
        line.endpoint,
        methods=POST,
        name="line-session",
    ),
    Route("/api/update", update.offered, methods=GET, name="update"),
    Route("/api/update", update.confirmed, methods=POST, name="update-confirm"),
    Route("/api/update/state", update.state_of, methods=GET, name="update-state"),
)
