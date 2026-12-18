"""The list of the project's threads that `plannotator inbox call read_thread` gives with no id:
one short row each, newest activity first, up to its limit (Plannotator's
`packages/server/inbox-mcp.ts`, read_thread and `InboxAgentThreadRow`, at its commit `8c71100` of
2026-12-04)."""

from lem.records.base import Frozen, Moment

# The Inbox's most rows in one list (`limit` of read_thread, `max(100)` in
# `packages/server/inbox-mcp.ts` at `8c71100`).
MOST_ROWS = 100


class Far(Frozen, frozen=True, kw_only=True):
    """The computer of a row from another computer the Inbox is linked to, by its name."""

    name: str


class ThreadRow(Frozen, frozen=True, kw_only=True):
    """A thread's newest activity and the owner's last message, never an Inbox note. This Inbox
    cannot read a linked `machine`'s row by id. `tagged_you` can reach across projects but needs
    a named caller (`agentThreadRow` and `read_thread` in Plannotator's
    `packages/server/inbox-mcp.ts`, read 2026-12-07).
    """

    thread_id: str
    thread_name: str | None
    last_person_message_id: str | None
    unread: bool = False
    machine: Far | None = None
    last_at: Moment | None = None
    last_person_at: Moment | None = None
    tagged_you: bool = False


class ThreadList(Frozen, frozen=True, kw_only=True):
    """What `read_thread` prints with no id: the threads, newest activity first, up to the
    limit asked."""

    threads: tuple[ThreadRow, ...]


def list_call(limit: int, project: str) -> dict[str, object]:
    """The arguments of read_thread that list every thread of the project `project`: of any
    session (`asked_by: "anyone"`, as the default is the caller's own when a session is known),
    archived ones too, up to `limit`, at most MOST_ROWS."""
    return {
        "asked_by": "anyone",
        "include_resolved": True,
        "limit": min(limit, MOST_ROWS),
        "project_path": project,
    }
