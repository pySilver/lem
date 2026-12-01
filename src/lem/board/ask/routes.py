"""A question card's page and headers on the task's board, to read: the board takes no answer of
it (the owner answers in the task's session at the Mac, or in his Inbox)."""

from starlette.routing import Route

from lem.board.ask import page

CARD = "/{host}/{workspace}/tasks/{slug}/cards/{page}"

ROUTES = (
    Route(f"{CARD}/", page.endpoint, methods=("GET",), name="ask-card"),
    Route(CARD, page.endpoint, methods=("GET",), name="ask-card-no-slash"),
)
