"""The owner's Inbox at its local address, as a stand-in for `httpx.MockTransport`: it lists its
tools as the Inbox does (`tools/list` holds `send_message`), and hands every other call to the
case's own handler.

`served` is such a handler for the fake Plannotator (`fakes/plannotator.py`): the server's
`send_message` reaches the fake's `send` with the call's fields, and a refusal of the fake comes
back as the Inbox's tool error, its words `CODE: WHY`, which the server's client keeps whole
(`addons/inbox/client.py`, `receipt`)."""

import json
from typing import TYPE_CHECKING

import httpx

from lem.kernel.errors import Refusal
from lem.ports.plannotator_inbox import Message

if TYPE_CHECKING:
    from collections.abc import Callable

    from fakes.plannotator import FakePlannotator

type Handler = Callable[[httpx.Request], httpx.Response]
TOOLS = {"tools": [{"name": "send_message"}, {"name": "read_thread"}]}
# The start of the fake's words for a refused send (`fakes/plannotator.SEND_REFUSED`).
REFUSED = " was refused: "


def answering(handler: Handler) -> Handler:
    """The Inbox's answer to the list of its tools, and the case's to the rest."""

    def answer(request: httpx.Request) -> httpx.Response:
        if json.loads(request.content).get("method") == "tools/list":
            return httpx.Response(
                200, json={"jsonrpc": "2.0", "id": 1, "result": TOOLS}
            )
        return handler(request)

    return answer


def tool(result: dict[str, object]) -> httpx.Response:
    """The Inbox's JSON-RPC answer with the tool's `result`."""
    return httpx.Response(200, json={"jsonrpc": "2.0", "id": 1, "result": result})


def served(fake: FakePlannotator) -> Handler:
    """The Inbox whose `send_message` is the fake's `send`, with the list of its tools."""

    def answer(request: httpx.Request) -> httpx.Response:
        params = json.loads(request.content)["params"]
        assert params["name"] == "send_message", params["name"]
        given = params["arguments"]
        message = Message(
            thread=given.get("thread") or "",
            body=given["body"],
            subject=given.get("subject"),
            reply_to=given.get("reply_to"),
            supersedes=tuple(given.get("supersedes") or ()),
            attachments=tuple(given.get("attachments") or ()),
            idempotency_key=given.get("idempotency_key"),
        )
        try:
            sent = fake.send(message)
        except Refusal as refusal:
            code = refusal.code.removeprefix("plannotator-")
            said = refusal.why.partition(REFUSED)[2] or refusal.why
            words = {"type": "text", "text": f"{code}: {said}"}
            return tool({"isError": True, "content": [words]})
        receipt = {
            "message_id": sent.message_id,
            "thread_id": sent.thread_id,
            "url": sent.url,
        }
        return tool({"structuredContent": receipt})

    return answering(answer)
