"""The server's reads of the Inbox for the owner's words (`words.py`): a thread, and the list of
the project's threads, through the look's own call of the Inbox, under the main checkout's
project and no session (`client.Inbox`)."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

import msgspec

from lem.addons.inbox import asks_port, client
from lem.ports.plannotator_list import ThreadList, list_call

if TYPE_CHECKING:
    from lem.ports.plannotator_list import ThreadRow
    from lem.ports.plannotator_threads import Thread


@dataclass(frozen=True, slots=True)
class Reading:
    """The look's call of the Inbox, as the take of the owner's words reads it."""

    service: client.Inbox

    def thread(self, thread_id: str) -> Thread:
        """The thread `thread_id` with every message."""
        return asks_port.thread_read(self.service, thread_id)

    def listed(self, limit: int) -> tuple[ThreadRow, ...]:
        """The project's threads of any session, archived ones too, newest activity first, up
        to `limit`."""
        given = list_call(limit, str(self.service.cwd))
        found = self.service.call("read_thread", given, None)
        try:
            return msgspec.convert(found, ThreadList).threads
        except msgspec.ValidationError as error:
            raise client.failed(
                f"the Inbox did not list the threads: {error}"
            ) from error
