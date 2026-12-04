"""The Inbox notes of the release before that Lem's board server keeps for a task's session
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "A wait from the release before").

The release before sent the owner a message of its own for the interview's and for the criteria's
hold; this release sends none, as the session's ask is the message. Each such message already in
the Inbox, the server keeps until a session of the task read it, and names it in the task's
folder (`inbox/kept.json`, which the server alone writes); `lem ask show` lists each with the
owner's replies to it and marks it read (`inbox/read.json`, which the session alone writes);
then the server withdraws it. Two files, one writer each, so no write takes another's back.
"""

from typing import Literal

from lem.records.base import Frozen, Moment

# The hold an old note was sent for: the interview's, or the criteria's (also an interview's
# once its questions ended, as the row of the release before had it).
type NoteKind = Literal["interview", "criteria"]


class OldNote(Frozen, frozen=True, kw_only=True):
    """One old note in the Inbox: its message, its thread and the thread's address, the hold
    it was sent for, and when that hold began."""

    message_id: str
    thread_id: str
    url: str | None = None
    kind: NoteKind
    since: Moment


class OldNotes(Frozen, frozen=True, kw_only=True):
    """The old notes the server keeps for a task, in the order it sent them."""

    notes: tuple[OldNote, ...] = ()


class ReadNotes(Frozen, frozen=True, kw_only=True):
    """The messages of old notes a session of the task read, by their ids."""

    read: tuple[str, ...] = ()
