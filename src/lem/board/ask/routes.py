"""A question card's page, headers, and answer on the task's board. The answer writes the task's
record, so it runs through `acting.renewed`, as every act of the board does, but reads the kept
board again after its reply: the card shows that reply before the push of its new line comes."""

from functools import partial

from starlette.routing import Route

from lem.board.acts import acting
from lem.board.ask import page, post

CARD = "/{host}/{workspace}/tasks/{slug}/cards/{page}"

ROUTES = (
    Route(f"{CARD}/", page.endpoint, methods=("GET",), name="ask-card"),
    Route(CARD, page.endpoint, methods=("GET",), name="ask-card-no-slash"),
    Route(
        f"{CARD}/answer",
        partial(acting.renewed, act=post.endpoint, after_reply=True),
        methods=("POST",),
        name="ask-answer",
    ),
)
