"""The owner's one act from the board (`surfaces.md` B): on a task, go to its session, opened first
when none carries it (`session.py`)."""

from starlette.routing import Route

from lem.board.acts import session

ROUTES = (
    Route(
        "/{host}/{workspace}/tasks/{slug}/session",
        session.endpoint,
        methods=("POST",),
        name="session",
    ),
)
