"""A task's thread in the Plannotator Inbox, as the parts of Lem that need only that see it: a
message to the thread, the thread, the list of the project's threads, and the stop of a page
(`ports/plannotator.py`).

The send of an ask, the read of its replies and the effects an answer owes need nothing more, so
Lem's board server gives them through its own call of the Inbox (`addons/inbox/asks_port.py`) as
a session's command gives them through the whole port.

The proof of the owner's reply on a command in his name reads only a thread (`Replies`), the one
of the question Lem sent for the act (`Put`): the board's record of the Inbox names it for a merge,
the review's stop and a breaker (`addons/inbox/asked_for.py`), and the receipt of an ask for the
criteria and a talk's question.
"""

from typing import TYPE_CHECKING, Protocol

from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.ports.plannotator import Page
    from lem.ports.plannotator_inbox import Message, Sent
    from lem.ports.plannotator_list import ThreadRow
    from lem.ports.plannotator_threads import Thread


class Put(Frozen, frozen=True, kw_only=True):
    """The question Lem sent to the owner for one act: its thread, its message, and the key of
    its question block when the message holds more than one."""

    thread_id: str
    message_id: str
    key: str | None = None


class Replies(Protocol):
    """A thread, for the proof of his reply."""

    def thread(self, thread_id: str) -> Thread: ...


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
