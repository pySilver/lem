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
    """One thread of the list: its id, its name (a task's slug for a thread of Lem's), the
    owner's last message in it (None when he wrote none; the Inbox's own notes never count),
    whether he wrote in it something no agent read yet, and the computer it is on, for a row of
    another computer the Inbox is linked to (`machine`), which this computer's Inbox cannot
    read by its id; the moment of its newest message and of the owner's last one (`last_at`,
    `last_person_at`), and whether the owner tagged the caller in it (`tagged_you`), a thread
    of this project or of another one, which a list that names no caller never marks, as
    `agentThreadRow` and the description of read_thread in Plannotator's
    `packages/server/inbox-mcp.ts` name them (read in its program on 2026-12-07)."""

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
