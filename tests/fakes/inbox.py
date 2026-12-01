"""The owner's Inbox at its local address, as a stand-in for `httpx.MockTransport`: it lists its
tools as the Inbox does (`tools/list` holds `send_message`), and hands every other call to the
case's own handler."""

import json
from typing import TYPE_CHECKING

import httpx

if TYPE_CHECKING:
    from collections.abc import Callable

type Handler = Callable[[httpx.Request], httpx.Response]
TOOLS = {"tools": [{"name": "send_message"}, {"name": "read_thread"}]}


def answering(handler: Handler) -> Handler:
    """The Inbox's answer to the list of its tools, and the case's to the rest."""

    def answer(request: httpx.Request) -> httpx.Response:
        if json.loads(request.content).get("method") == "tools/list":
            return httpx.Response(
                200, json={"jsonrpc": "2.0", "id": 1, "result": TOOLS}
            )
        return handler(request)

    return answer
