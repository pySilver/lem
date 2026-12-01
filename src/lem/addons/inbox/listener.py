"""Whether the service at the Inbox's port is the Inbox, before it gets a task's words.

The port comes from the Inbox's status, read at the start of the look; a send posts the task's
words to that port. So a send first asks the port for its tools (`tools/list`, which carries
none of a task's words): only a service whose tools hold `send_message` gets the message.
"""

import msgspec

from lem.records.base import Frozen

LISTING = msgspec.json.encode(
    {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
)
SEND = "send_message"


class Named(Frozen, frozen=True, kw_only=True):
    """One tool of the service."""

    name: str = ""


class Tools(Frozen, frozen=True, kw_only=True):
    """The service's tools."""

    tools: tuple[Named, ...] = ()


class Listed(Frozen, frozen=True, kw_only=True):
    """The JSON-RPC reply to `tools/list`."""

    tools: Tools | None = msgspec.field(default=None, name="result")


def is_inbox(body: bytes) -> bool:
    """Whether the reply lists the Inbox's tool that sends a message."""
    try:
        found = msgspec.json.decode(body, type=Listed)
    except msgspec.DecodeError:
        return False
    listed = found.tools.tools if found.tools else ()
    return any(tool.name == SEND for tool in listed)
