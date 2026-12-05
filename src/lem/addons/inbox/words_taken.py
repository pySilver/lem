"""The server's take of the owner's words in one workspace (`words.py`;
`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 3 and decision 8 of the task).

One list call of the project's threads (`app/asks/inbox_words.py`), and for each task that did
not end, a thread of the task is read only when the owner's last message in it is not the one the
take kept last (`Record.taken`). Each word in it that no take ran runs as `app/owner/heard.py`
says: a word on a task wakes its live session with `lem: SLUG owner`, and "busy" and "back" reach
every repository of the machine's board. The thread's last message is kept once every word in it
was taken, so a word that waits (a refusal that may pass) is read again at the next look. The
ids the take keeps only save reads: the task's record (`Task.heard`) keeps a word from running
twice, also when a session took it first.
"""

import logging
from typing import TYPE_CHECKING

from lem.addons.inbox import store
from lem.app.asks import inbox_heard, inbox_words
from lem.app.owner import heard
from lem.store import tasks

if TYPE_CHECKING:
    from lem.addons.inbox.words_ears import Ears
    from lem.ports.plannotator_list import ThreadRow
    from lem.records.base import Moment
    from lem.store.places import Workspace

LOGGER = logging.getLogger(__name__)
type Lines = tuple[str, ...]


def fresh_of(
    where: Workspace, rows: tuple[ThreadRow, ...], seen: dict[str, str]
) -> dict[tuple[str, str], str]:
    """Each task's thread, by the task and the thread, whose last message of the owner's is
    not the one `seen` keeps: that message."""
    lasts = {row.thread_id: row.last_person_message_id for row in rows}
    found: dict[tuple[str, str], str] = {}
    for record in inbox_words.going(where.state):
        for thread_id in inbox_words.ids_of(record, rows):
            last = lasts.get(thread_id)
            if last is not None and last != seen.get(thread_id):
                found[record.task.slug, thread_id] = last
    return found


def line_of(slug: str, one: inbox_heard.WordTaken) -> str:
    """Why a word of the task `slug` waits, on one line."""
    return f"{slug}: {one.word}: {one.said}"


def in_thread(where: Workspace, ears: Ears, slug: str, thread_id: str) -> Lines:
    """Run each word of the owner's in the task's thread `thread_id` that no take ran; why
    each that waits does."""
    thread = ears.reading.thread(thread_id)
    found = inbox_heard.heard_in(tasks.read(where.state, slug), (thread,))
    done = heard.taken(ears.reach, ears.machine, slug, found)
    for one in done:
        LOGGER.warning(
            "lem serve: %s: the owner said %r in the Inbox: %s",
            where.checkout.name,
            one.word,
            one.said,
        )
    waiting = [word for word in done if not word.took]
    return tuple(line_of(slug, word) for word in waiting)


def ran(
    where: Workspace, ears: Ears, fresh: dict[tuple[str, str], str]
) -> tuple[list[str], dict[str, str]]:
    """Take the words of each thread of `fresh`: why each word that waits does, and the
    owner's last message of each thread whose words were all taken."""
    waits: list[str] = []
    kept: dict[str, str] = {}
    for key, last in fresh.items():
        left = in_thread(where, ears, *key)
        waits.extend(left)
        if not left:
            kept[key[1]] = last
    return waits, kept


def taken(where: Workspace, ears: Ears, now: Moment) -> Lines:
    """Take the words of each task's threads that have a message of the owner's the take did
    not keep; why each word that waits does."""
    rows = inbox_words.rows(ears.reading, where.state)
    seen = {one.thread: one.message for one in store.read(where.state).taken}
    waits, kept = ran(where, ears, fresh_of(where, rows, seen))
    noted(where, kept, now)
    return tuple(waits)


def noted(where: Workspace, kept: dict[str, str], now: Moment) -> None:
    """Keep the owner's last message of each thread whose words were taken."""
    if kept:
        store.taken_kept(where.state, kept, now)
