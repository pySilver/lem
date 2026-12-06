"""A task's threads in the Inbox (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task
3 and decision 8 of the task; `docs/plans/2026-12-06-his-inbox-words-always-answered.md`, task 1).

Every message of Lem's to a task goes to the thread named by its slug (`model/asks/made.py`,
`addons/inbox/payload.py`), so a task's threads are those its asks' receipts name and those of
the Inbox's list whose name is the slug: a reply under a plan message of the server's, which no
ask names, is found all the same. Lem's board server, at each look (`addons/inbox/
words_taken.py`), and a session's take of his replies and his words (`inbox_thread.py`,
`app/owner/heard_inbox.py`) both find them by `ids_of`.

The list is one call, of every session's threads, archived ones too, newest activity first, of
the most rows the Inbox gives (`MOST_ROWS`). No count of the workspace's records can hold every
thread once they are more than the Inbox gives, so the list asks for all it gives: a reply of the
owner's is activity of its thread and brings it to the top, so it is in the list at the next look
unless 100 or more other threads got newer activity before it. A row of another computer the
Inbox is linked to is no thread of this one.
"""

from typing import TYPE_CHECKING

from lem.ports.plannotator_list import MOST_ROWS
from lem.store import survey

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_list import ThreadRow
    from lem.ports.plannotator_messages import Threads
    from lem.ports.plannotator_threads import Thread
    from lem.records.record import Record


def held(state: Path) -> tuple[Record, ...]:
    """The record of each task the workspace `state` still holds, ended ones too, each that
    reads: the owner's "busy" or "back" in the thread of a task that ended is his word all the
    same."""
    return survey.records(state).readable


def rows(inbox: Threads) -> tuple[ThreadRow, ...]:
    """The rows of this computer's Inbox: one list call, of the most rows the Inbox gives."""
    listed = inbox.listed(MOST_ROWS)
    return tuple(row for row in listed if row.machine is None)


def ids_of(record: Record, found: tuple[ThreadRow, ...]) -> tuple[str, ...]:
    """The task's threads: those its asks' receipts name, then those of the rows `found` whose
    name is its slug, each once."""
    slug = record.task.slug
    sent = (ask.receipt.thread_id for ask in record.task.asks if ask.receipt)
    named = (row.thread_id for row in found if row.thread_name == slug)
    return tuple(dict.fromkeys((*sent, *named)))


def threads_of(record: Record, inbox: Threads) -> dict[str, Thread]:
    """Each thread of the task, by `ids_of`, read once."""
    ids = ids_of(record, rows(inbox))
    return {thread_id: inbox.thread(thread_id) for thread_id in ids}
