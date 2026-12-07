"""The owner's words in the repository since a moment, from each channel, for `lem corrections
said` and the retro that reads it: what he typed in the agent's sessions and his answers on the
question pages that reached them (`ports/said.py:SessionWords`), his notes on the repository's
documents (`ports/said.py:Notes`), his replies in the Inbox threads of the project
(`said_inbox.py`), and his answers on Lem's own pages (`said_pages.py`).

Every reader reads files and programs of this machine; nothing is sent anywhere, so the read
needs no yes of the machine's (decision 4 of the plan of 2026-12-07). A reader that cannot read
its source (no Plannotator, no Inbox that runs, a folder that does not read) gives no entries and
one line of `problems` that names it, and the others still answer; a channel the owner does not
use gives no entries and no line. Each entry is listed once, oldest first: the same words at the
same moment in two transcripts (a session resumed into a new file) are one entry, and two notes
of one bundle that differ in their kind or in the text they mark are two.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.addons.corrections.said_inbox import inbox_heard
from lem.addons.corrections.said_pages import pages_heard
from lem.kernel.errors import Fault, Refusal
from lem.ports.said import Heard, Said
from lem.records.base import Frozen, Moment

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.ports.plannotator_messages import Threads
    from lem.ports.said import Notes, SessionWords
    from lem.records.record import Record


class Spoken(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """What `lem corrections said` prints: the moment it read from (None for everything), his
    words oldest first, and one line for each place it could not read."""

    since: Moment | None
    entries: tuple[Said, ...]
    problems: tuple[str, ...]


@dataclass(frozen=True, kw_only=True, slots=True)
class Readers:
    """Where the owner's words are read: the agent's sessions, Plannotator's notes, the Inbox's
    threads, and the task records (read when the read comes to them, so that a record that
    does not read is one problem)."""

    sessions: SessionWords
    notes: Notes
    threads: Threads
    records: Callable[[], tuple[Record, ...]]


def spoken(readers: Readers, since: Moment | None) -> Spoken:
    """His words since `since` from each channel."""
    heard = (
        guarded("typed and page", lambda: readers.sessions.heard(since)),
        guarded("notes", lambda: readers.notes.notes(since)),
        guarded("inbox", lambda: inbox_heard(readers.threads, since)),
        guarded("page", lambda: Heard(entries=pages_heard(readers.records(), since))),
    )
    entries = sorted(once(heard), key=lambda said: said.at)
    problems = tuple(line for one in heard for line in one.problems)
    return Spoken(since=since, entries=tuple(entries), problems=problems)


def once(heard: tuple[Heard, ...]) -> list[Said]:
    """Each entry of `heard` once, by its channel, moment, words and place but its session, and
    for a note its kind and the text it marks: the notes of one bundle share its moment, and a
    deletion holds no words."""
    kept: dict[tuple[object, ...], Said] = {}
    for one in heard:
        for said in one.entries:
            key = (
                said.channel,
                said.at,
                said.text,
                said.document,
                said.thread,
                said.kind,
                said.quote,
            )
            kept.setdefault(key, said)
    return list(kept.values())


def guarded(channel: str, read: Callable[[], Heard]) -> Heard:
    """What `read` heard, or one line of `problems` that names the channel when it could not
    read its source."""
    try:
        return read()
    except Refusal as refused:
        return Heard(problems=(f"{channel}: {refused.why}; {refused.fix}",))
    except Fault as fault:
        return Heard(problems=(f"{channel}: {fault}",))
