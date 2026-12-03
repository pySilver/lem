"""A thread of the Inbox as `plannotator inbox call read_thread` gives it with a `thread_id` and
`format: "full"`: its id and every message, oldest first (Plannotator's
`packages/server/inbox-mcp.ts`, read_thread's `format: "full"`)."""

from typing import Literal

from lem.records.base import Frozen


class Author(Frozen, frozen=True, kw_only=True):
    """Who wrote a message: the person, or an agent."""

    kind: Literal["person", "agent"]


class ThreadMessage(Frozen, frozen=True, kw_only=True):
    """One message of a thread: its id, who wrote it, its text, and the message it answers."""

    id: str
    author: Author
    body: str
    reply_to: str | None


class Thread(Frozen, frozen=True, kw_only=True):
    """A thread: its id, and every message."""

    thread_id: str
    messages: tuple[ThreadMessage, ...]


class ThreadRead(Frozen, frozen=True, kw_only=True):
    """What `read_thread` prints for one thread."""

    thread: Thread
