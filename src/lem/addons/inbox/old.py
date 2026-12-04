"""The notes of the release before for the interview's and the criteria's holds, which this
release no longer sends: the look keeps each that is already in the Inbox until a session of its
task read it, and only then withdraws it (`docs/plans/2026-12-04-questions-on-plannotator.md`,
"A wait from the release before"; `app/asks/old_notes.py`).

Before its rules, a look marks as kept each sent note whose row is such a hold of the same
moment (`Entry.kept`, `Look.shaped`). A kept note stays while no session of its task read it,
and goes once one did (`Look.read`), or once its task ended or has no record, as no session of
it reads one then. After each look, each task the look saw gets the list of its kept notes in its
folder, for `lem ask show`: a note the look withdrew leaves the list, and a task with none keeps
no list and no read marks.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.addons.inbox.records import Act
from lem.app.asks import old_notes
from lem.model.owner.need import ENDED
from lem.records.old_notes import OldNote

if TYPE_CHECKING:
    from lem.addons.inbox.records import Entry, Look, Record
    from lem.app.owner.looking import Looked
    from lem.app.sessions.here import Here

CRITERIA = "criteria"


def marked(record: Record, look: Look) -> Record:
    """`record` with each sent note of a row of the interview's or the criteria's hold of the
    same moment marked as kept."""
    entries = tuple(marked_one(entry, look) for entry in record.entries)
    return msgspec.structs.replace(record, entries=entries)


def marked_one(entry: Entry, look: Look) -> Entry:
    """`entry` marked as kept when it is a sent note of a row of the interview's or the
    criteria's hold, of the same moment."""
    sent = entry.sent
    shaped = (entry.wait.key, entry.wait.since) in look.shaped
    if entry.kept or not shaped or sent is None or not sent.thread_id:
        return entry
    return msgspec.structs.replace(entry, kept=True)


def act(look: Look, entry: Entry) -> Act | None:
    """What a kept note needs: kept while no session of its task read it; once one did or its
    task ended, withdrawn while the Inbox runs, or forgotten when it went with no session and
    so holds no question to withdraw, as a note is today (`rules.action`); None for an entry
    that is not kept."""
    if not entry.kept:
        return None
    message = entry.sent.message_id if entry.sent else None
    ended = look.open is not None and entry.wait.task not in look.open
    if message not in look.read and not ended:
        return Act.keep
    if not entry.wait.session:
        return Act.forget
    return Act.withdraw if look.door.running else Act.keep


def open_tasks(seen: Looked) -> frozenset[str]:
    """The tasks of `seen` that did not end."""
    tasks = (look.record.task for look in seen.looks)
    return frozenset(task.slug for task in tasks if task.status not in ENDED)


def read_of(called: Here, seen: Looked) -> frozenset[str]:
    """The messages of old notes the sessions of the tasks of `seen` read."""
    slugs = (look.record.task.slug for look in seen.looks)
    marks = (old_notes.read_of(called.folder(slug)) for slug in slugs)
    return frozenset().union(*marks)


def note_of(entry: Entry) -> OldNote | None:
    """The kept `entry` as its task's list names it, or None for any other entry."""
    sent = entry.sent
    if not entry.kept or sent is None or not sent.thread_id:
        return None
    wait = entry.wait
    return OldNote(
        message_id=sent.message_id,
        thread_id=sent.thread_id,
        url=sent.url,
        kind=CRITERIA if wait.kind == CRITERIA else "interview",
        since=wait.since,
    )


def published(called: Here, seen: Looked, record: Record) -> None:
    """Name each task's kept notes in its folder."""
    for look in seen.looks:
        slug = look.record.task.slug
        mine = (entry for entry in record.entries if entry.wait.task == slug)
        notes = tuple(filter(None, map(note_of, mine)))
        old_notes.keep(called.folder(slug), notes)
