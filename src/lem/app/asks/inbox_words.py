"""A task's threads in the Inbox (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task
3 and decision 8 of the task).

Every message of Lem's to a task goes to the thread named by its slug (`model/asks/made.py`,
`addons/inbox/payload.py`), so a task's threads are those its asks' receipts name and those of
the Inbox's list whose name is the slug: a reply under a plan message of the server's, which no
ask names, is found all the same. Lem's board server, at each look (`addons/inbox/
words_taken.py`), and a session's take of his replies and his words (`inbox_thread.py`,
`app/owner/heard_inbox.py`) both find them by `ids_of`.

The list is one call, of every session's threads, archived ones too, newest activity first; its
limit is the count of the repository's tasks that did not end and MARGIN, so every task's thread
is in it whatever the order. A row of another computer the Inbox is linked to is no thread of
this one.
"""

from typing import TYPE_CHECKING

from lem.model.task import claim
from lem.store import survey

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_list import ThreadRow
    from lem.ports.plannotator_messages import Threads
    from lem.ports.plannotator_threads import Thread
    from lem.records.record import Record

# The rows beside the tasks' own: other sessions of the project write threads of their own,
# which may be newer than a task's. A guess (2026-12-05): the Inbox's own default list.
MARGIN = 20


def going(state: Path) -> tuple[Record, ...]:
    """The records of the workspace `state`'s tasks that did not end, each that reads."""
    found = survey.records(state).readable
    return tuple(one for one in found if one.task.status not in claim.ENDED)


def limit_of(state: Path) -> int:
    """The list's limit: the tasks of the workspace `state` that did not end, each whose
    record does not read too, and MARGIN."""
    unread = survey.records(state).unread
    return len(going(state)) + len(unread) + MARGIN


def rows(inbox: Threads, state: Path) -> tuple[ThreadRow, ...]:
    """The rows of this computer's Inbox: one list call, with the limit of `limit_of`."""
    listed = inbox.listed(limit_of(state))
    return tuple(row for row in listed if row.machine is None)


def ids_of(record: Record, found: tuple[ThreadRow, ...]) -> tuple[str, ...]:
    """The task's threads: those its asks' receipts name, then those of the rows `found` whose
    name is its slug, each once."""
    slug = record.task.slug
    sent = (ask.receipt.thread_id for ask in record.task.asks if ask.receipt)
    named = (row.thread_id for row in found if row.thread_name == slug)
    return tuple(dict.fromkeys((*sent, *named)))


def threads_of(state: Path, record: Record, inbox: Threads) -> dict[str, Thread]:
    """Each thread of the task in the workspace `state`, by `ids_of`, read once."""
    ids = ids_of(record, rows(inbox, state))
    return {thread_id: inbox.thread(thread_id) for thread_id in ids}
