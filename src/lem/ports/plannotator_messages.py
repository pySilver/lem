"""A task's thread in the Plannotator Inbox, as the parts of Lem that need only that see it: a
message to the thread, the thread, the list of the project's threads, and the stop of a page
(`ports/plannotator.py`).

The send of an ask, the read of its replies and the effects an answer owes need nothing more, so
Lem's board server gives them through its own call of the Inbox (`addons/inbox/asks_port.py`) as
a session's command gives them through the whole port.
"""

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from lem.ports.plannotator import Page
    from lem.ports.plannotator_inbox import Message, Sent
    from lem.ports.plannotator_list import ThreadRow
    from lem.ports.plannotator_threads import Thread


class Messages(Protocol):
    """A message to a task's thread, and a thread."""

    def send(self, message: Message) -> Sent: ...
    def thread(self, thread_id: str) -> Thread: ...


class Threads(Protocol):
    """A thread, and the list of the project's threads: every thread of any session, archived
    ones too, newest activity first, up to `limit`."""

    def thread(self, thread_id: str) -> Thread: ...
    def listed(self, limit: int) -> tuple[ThreadRow, ...]: ...


class Effects(Messages, Protocol):
    """What the effects an answer owes call: a message to a task's thread, and the stop of a
    page."""

    def stop(self, page: Page) -> None: ...
