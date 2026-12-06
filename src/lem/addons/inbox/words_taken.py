"""The server's take of the owner's words in one workspace (`words.py`;
`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 3 and decision 8 of the task;
`docs/plans/2026-12-06-his-inbox-words-always-answered.md`, task 1).

One list call of the project's threads (`app/asks/inbox_words.py`), and for each task the
workspace still holds, ended ones too, a thread of the task is read only when the owner's last
message in it is not the one the take kept last (`Record.taken`). The read comes first, in every
workspace of the machine, before any word runs (`words_all.py`). Then each word in a thread that
no take ran runs as `app/owner/heard.py` says: a word on a task wakes its live session with
`lem: SLUG owner`, and "busy" and "back" reach every repository of the machine's board, but a
"busy" or "back" that a newer one of the same look outranks (`Older`) is kept and runs nothing.
The thread's last message is kept once every word in it was taken, so a word that waits (a
refusal that may pass) is read again at the next look. The ids the take keeps only save reads:
the task's record (`Task.heard`) keeps a word from running twice, also when a session took it
first.
"""

import logging
from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.addons.inbox import store
from lem.app.asks import inbox_heard, inbox_words
from lem.app.owner import heard, heard_kept
from lem.store import tasks

if TYPE_CHECKING:
    from lem.addons.inbox.words_ears import Ears
    from lem.ports.plannotator_list import ThreadRow
    from lem.ports.plannotator_threads import Thread
    from lem.records.base import Moment
    from lem.store.places import Workspace

LOGGER = logging.getLogger(__name__)
type Lines = tuple[str, ...]
# Each "busy" or "back" of the look that a newer one outranks, by its reply: that newer one.
type Older = dict[str, inbox_heard.Heard]


@dataclass(frozen=True, kw_only=True, slots=True)
class Fresh:
    """A task's thread whose last message of the owner's the take did not keep: the task, the
    thread as the look read it, that message, and the words in it that no take took."""

    slug: str
    thread: Thread
    last: str
    said: tuple[inbox_heard.Heard, ...]


def fresh_of(
    where: Workspace, rows: tuple[ThreadRow, ...], seen: dict[str, str]
) -> dict[tuple[str, str], str]:
    """Each thread of a task the workspace holds, ended ones too, by the task and the thread,
    whose last message of the owner's is not the one `seen` keeps: that message."""
    lasts = {row.thread_id: row.last_person_message_id for row in rows}
    found: dict[tuple[str, str], str] = {}
    for record in inbox_words.held(where.state):
        for thread_id in inbox_words.ids_of(record, rows):
            last = lasts.get(thread_id)
            if last is not None and last != seen.get(thread_id):
                found[record.task.slug, thread_id] = last
    return found


def fresh_one(where: Workspace, ears: Ears, key: tuple[str, str], last: str) -> Fresh:
    """Read the thread of `key`, a task and its thread, and the words in it no take took."""
    slug, thread_id = key
    thread = ears.reading.thread(thread_id)
    said = inbox_heard.heard_of(tasks.read(where.state, slug), thread)
    return Fresh(slug=slug, thread=thread, last=last, said=tuple(said))


def read(where: Workspace, ears: Ears) -> tuple[Fresh, ...]:
    """Read each thread of the workspace's tasks that has a message of the owner's the take
    did not keep, and the words in it, before any word runs."""
    rows = inbox_words.rows(ears.reading)
    seen = {one.thread: one.message for one in store.read(where.state).taken}
    found = fresh_of(where, rows, seen).items()
    return tuple(fresh_one(where, ears, *one) for one in found)


def words_in(where: Workspace, ears: Ears, fresh: Fresh, older: Older) -> heard.Taken:
    """Run each word of the owner's in the thread `fresh` that no take ran, and keep each that
    a newer one outranks, without running it."""
    record = tasks.read(where.state, fresh.slug)
    found = inbox_heard.heard_in(record, (fresh.thread,))
    run = tuple(said for said in found if said.reply not in older)
    done = heard.taken(ears.reach, ears.machine, fresh.slug, run)
    passed = tuple(
        heard_kept.passed(where.state, fresh.slug, said, older[said.reply])
        for said in found
        if said.reply in older
    )
    return (*done, *passed)


def in_thread(where: Workspace, ears: Ears, fresh: Fresh, older: Older) -> Lines:
    """Take the words of the thread `fresh`; why each that waits does."""
    slug = fresh.slug
    waits: list[str] = []
    for word in words_in(where, ears, fresh, older):
        LOGGER.warning(
            "lem serve: %s: the owner said %r in the Inbox: %s",
            where.checkout.name,
            word.word,
            word.said,
        )
        if not word.took:
            waits.append(f"{slug}: {word.word}: {word.said}")
    return tuple(waits)


def took(
    where: Workspace, ears: Ears, fresh: tuple[Fresh, ...], older: Older, now: Moment
) -> Lines:
    """Take the words of the threads `fresh` the look read, and keep the owner's last message
    of each thread whose words were all taken; why each word that waits does."""
    waits: list[str] = []
    kept: dict[str, str] = {}
    for one in fresh:
        left = in_thread(where, ears, one, older)
        waits.extend(left)
        if not left:
            kept[one.thread.thread_id] = one.last
    if kept:
        store.taken_kept(where.state, kept, now)
    return tuple(waits)
