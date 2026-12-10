"""The server's own way to an ask's thread: the message and the thread of the Plannotator port
(`ports/plannotator_messages.py`, `Effects`) through the look's call of the Inbox
(`client.Inbox`), and the stop of a page through the port's adapter.

The call names no session (`rpc.call`), so the Inbox files a message the server sends under no
session, as Lem's own; it is bounded by the time the look has left, and a send goes only to a
port whose tools are the Inbox's (`client.Inbox.trusted`). A send of an ask with the idempotency
key a session used before returns that session's message (a run of 0.29.18 on 2026-12-04, by
the case of `tests/contract/test_plannotator.py` read at 2b0b24b0c, which no test runs now).
"""

import os
from dataclasses import dataclass
from typing import TYPE_CHECKING

import msgspec

from lem.addons.inbox import client
from lem.app.asks import inbox
from lem.ports.plannotator_inbox import Sent
from lem.ports.plannotator_threads import ThreadRead

if TYPE_CHECKING:
    from lem.app.sessions.here import Here
    from lem.ports.plannotator import Page, Pages
    from lem.ports.plannotator_inbox import Message
    from lem.ports.plannotator_threads import Thread


@dataclass(frozen=True, slots=True, kw_only=True)
class ServerInbox:
    """The look's call of the Inbox, and the pages an answer's due effect stops."""

    service: client.Inbox
    pages: Pages

    def send(self, message: Message) -> Sent:
        """The message to its task's thread, filed under the main checkout's project and no
        session."""
        given = {**msgspec.to_builtins(message), "project_path": str(self.service.cwd)}
        self.service.trusted()
        found = self.service.call("send_message", given, None)
        try:
            return msgspec.convert(found, Sent)
        except msgspec.ValidationError as error:
            raise client.failed(
                f"the Inbox gave no receipt of the ask: {error}"
            ) from error

    def thread(self, thread_id: str) -> Thread:
        """The thread `thread_id` with every message, read without marking it read."""
        return thread_read(self.service, thread_id)

    def stop(self, page: Page) -> None:
        """Stop a page that an answer elsewhere ended."""
        self.pages.stop(page)


def thread_read(service: client.Inbox, thread_id: str) -> Thread:
    """The thread `thread_id` with every message, through the look's call of the Inbox, under
    the main checkout's project and no session."""
    given: dict[str, object] = {
        "thread_id": thread_id,
        "format": "full",
        "project_path": str(service.cwd),
    }
    found = service.call("read_thread", given, None)
    try:
        return msgspec.convert(found, ThreadRead).thread
    except msgspec.ValidationError as error:
        raise client.failed(f"the Inbox did not return the thread: {error}") from error


def bound(called: Here, service: client.Inbox) -> ServerInbox:
    """The server's way for the workspace `called` binds: the look's call of the Inbox, and the
    port's pages of the main checkout, which stop a page by its process and run no program."""
    pages = inbox.bound(called.where.checkout, os.environ)
    return ServerInbox(service=service, pages=pages)
