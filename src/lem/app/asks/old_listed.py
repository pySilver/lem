"""What `lem ask show` lists of each old note of the release before that Lem's board server keeps
in a task's thread (`old_notes.py`).

It reads the thread of each kept note, once for each thread, and lists the note with the
owner's replies after it, by their ids and words. An old criteria note names its wait's
question by the folder of the copy of the criteria it attaches, `inbox/QID/criteria.md`
(`model/owner/hold_question.py::asked_id`): the listing gives that question's whole id, which
`lem criteria approve --question ID` and `lem criteria change --typed --question ID` take, and
the mark of `criteria.md` (`--shown`) only while the copy is the criteria as they are now, so a
Yes to that note approves no other text. Then each note is marked read, and the server
withdraws it at its next look. The server decides nothing: only the session records an answer
to an old note.
"""

from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING

from lem.app.asks import old_notes, replies
from lem.app.criteria.where import NAME
from lem.model.criteria import digest
from lem.model.criteria.unblocked import unblocked
from lem.model.criteria.waits import TOPIC
from lem.records.base import Frozen
from lem.records.old_notes import NoteKind, OldNote

if TYPE_CHECKING:
    from lem.ports.plannotator_messages import Messages
    from lem.ports.plannotator_threads import Thread, ThreadMessage

# The replies no note lists: those Lem 0.4.26 took as his word, and the messages of the questions
# of the start again, whose replies to them alone only its own path carries
# (`app/tasks/again_picks.py`).
type Skips = tuple[replies.Heard, replies.Again]
# A task's folder and its name.
type Where = tuple[Path, str]


class Reply(Frozen, frozen=True, kw_only=True):
    """One reply of the owner to an old note: its id and his words."""

    id: str
    body: str


class Listed(Frozen, frozen=True, kw_only=True):
    """An old note as `lem ask show` lists it: the hold it was sent for, its message, its
    thread's address; for the criteria, the id of the wait's question it named, the copy it
    attached in the task's folder, and the mark of `criteria.md` while the copy is the criteria
    as they are now (None once they changed); and the owner's replies to it."""

    kind: NoteKind
    message: str
    thread: str | None = None
    question: str | None = None
    copy: str | None = None
    shown: str | None = None
    replies: tuple[Reply, ...] = ()


def copy_of(message: ThreadMessage | None) -> str | None:
    """The copy `inbox/QID/criteria.md` the message attaches, by its path in the task's
    folder, or None when it attaches none."""
    attached = message.attachments if message else ()
    for one in attached:
        path = Path(one.path)
        if path.name == NAME and path.parent.parent.name == old_notes.FOLDER:
            return Path(old_notes.FOLDER, path.parent.name, NAME).as_posix()
    return None


def shown_of(folder: Path, copy: str) -> str | None:
    """The mark of the task's `criteria.md` while the copy at `copy` of `folder` is those
    criteria as the release before showed them (each read as the release before read
    `criteria.md`, its newlines made one); None once they changed, or when either is not
    there."""
    sheet, attached = folder / NAME, folder / copy
    if not (sheet.is_file() and attached.is_file()):
        return None
    text = sheet.read_text(encoding="utf-8", errors="replace")
    same = unblocked(text) == attached.read_text(encoding="utf-8", errors="replace")
    return digest.shown(sheet.read_bytes()) if same else None


def replies_to(thread: Thread, message: str, skips: Skips) -> tuple[Reply, ...]:
    """The owner's replies in `thread` after the note's `message`, but those that Lem 0.4.26
    took as his word and his replies to the questions of the start again alone (`skips`)."""
    owners = replies.owners_after(thread, message, *skips)
    return tuple(Reply(id=one.id, body=one.body) for one in owners)


def listed_of(where: Where, skips: Skips, note: OldNote, thread: Thread) -> Listed:
    """The old `note` of the task `slug`, whose folder is `folder` (`where`), as read in its
    `thread`, with the owner's replies to it but those of `skips`."""
    folder, slug = where
    found = (one for one in thread.messages if one.id == note.message_id)
    copy = copy_of(next(found, None)) if note.kind == "criteria" else None
    qid = Path(copy).parent.name if copy else None
    return Listed(
        kind=note.kind,
        message=note.message_id,
        thread=note.url,
        question=f"{TOPIC}:{slug}:{qid}" if qid else None,
        copy=copy,
        shown=shown_of(folder, copy) if copy else None,
        replies=replies_to(thread, note.message_id, skips),
    )


def read(where: Where, skips: Skips, port: Messages) -> tuple[Listed, ...]:
    """Each old note the server keeps for the task `slug`, whose folder is `folder` (`where`),
    with the owner's replies to it but those of `skips`, each thread read once; then each is
    marked read."""
    notes = old_notes.kept_of(where[0])
    names = dict.fromkeys(kept.thread_id for kept in notes)
    threads = {name: port.thread(name) for name in names}
    listing = partial(listed_of, where, skips)
    found = tuple(listing(one, threads[one.thread_id]) for one in notes)
    old_notes.marked(where[0], tuple(one.message_id for one in notes))
    return found
