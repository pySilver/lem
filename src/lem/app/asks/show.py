"""`lem ask show SLUG`: what of the task's asks waits for the session, which every session of the
task runs at its start and on a wake (`docs/plans/2026-12-04-questions-on-plannotator.md`, "His
reply when the session that asked is gone" and "A wait from the release before").

It runs each effect an answer owes that is still due (`due.py`), and sends each ask of the Inbox
that has no receipt (`kept.unsent`: never one that waits in the session) as the session that runs
it, with the ask's stored idempotency key, and records that session as its sender (decision 2 of the
plan's ladder). It lists each ask with the key `ASK/N`
of each question that waits, the owner's replies that no `lem ask took` handled, by their ids, a
late answer of his to an ask that no longer waits among them (`late_listed.py`), and the waits that
no ask carries: an open card question of the release before, and the owner's hold of the
interview or of the criteria with no ask open for it. The ask of a version of the mockup comes
with the version and his answer on record, with its note. A moved ask whose questions wait in the
Inbox comes with the line the session says of the move, so that a session the board server woke
after the move says it (`model/asks/moved_line.py`). It calls the Inbox only when an ask or an
effect due needs it, and refuses an Inbox that does not run only when an ask is to be sent or
read, or an old note is kept; an effect due that fails stays due. With no ask that waits, it
reads the threads for late answers only when the Inbox runs.

It also lists each note of the release before that Lem's board server keeps in the task's thread
for the interview's or the criteria's hold, with the owner's replies to it, and marks it read, so
that the server withdraws it (`old_listed.py`): the session takes his words there first, as his
answer to the wait the note names, and asks nothing again that he answered there.
"""

from typing import TYPE_CHECKING

from lem.app.asks import due, late_listed, old_listed, old_notes, replies, send
from lem.app.asks import inbox as inboxes
from lem.app.tasks import release
from lem.kernel import clock
from lem.model.asks import kept, made, mockup_end, moved_line, waits
from lem.records.asks import CriteriaWait, Kind
from lem.records.base import Frozen
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator import Inbox, Plannotator
    from lem.records.asks import Ask


class Listed(Frozen, frozen=True, kw_only=True):
    """One ask of the task: its id, its kind, its thread's link once sent, how many of its
    questions wait and the key `ASK/N` of each, the criteria's wait it is bound to, whose
    question holds the owner's answer, for a moved ask whose questions wait in the Inbox,
    the line the session says of the move (`model/asks/moved_line.py`), and for the ask of a
    version of the mockup, the version it shows, and his answer on record with its note, so
    that a session after a hand-over acts on an answer the one before did not act on."""

    id: str
    kind: Kind
    thread: str | None = None
    waiting: int
    open: tuple[str, ...] = ()
    criteria: CriteriaWait | None = None
    say: str | None = None
    mockup: str | None = None
    answer: str | None = None
    note: str | None = None


class Shown(Frozen, frozen=True, kw_only=True):
    """The task's asks, those this command sent, the owner's replies no `took` handled, the
    waits no ask carries, each effect an answer owes that did not run and stays due, and the
    notes of the release before that the server keeps, with his replies to each."""

    asks: tuple[Listed, ...]
    sent: tuple[str, ...]
    replies: tuple[replies.Reply, ...]
    waits: tuple[waits.Wait, ...]
    due: tuple[str, ...] = ()
    old: tuple[old_listed.Listed, ...] = ()


def listed(ask: Ask) -> Listed:
    """The ask as the command lists it."""
    keys = tuple(
        f"{ask.id}/{question.number}"
        for question in ask.questions
        if question.state == "open"
    )
    version = mockup_end.is_version(ask)
    answer = ask.questions[0].answer if version and ask.questions else None
    return Listed(
        id=ask.id,
        kind=ask.kind,
        thread=ask.receipt.url if ask.receipt else None,
        waiting=len(keys),
        open=keys,
        criteria=ask.criteria,
        say=moved_line.line_of(ask),
        mockup=ask.mockup if version else None,
        answer=answer.words if answer else None,
        note=answer.note if answer else None,
    )


def sent_now(
    state: Path, slug: str, inbox: Inbox, claude: str | None
) -> tuple[str, ...]:
    """Send each ask with no receipt as the session that runs the command."""
    unsent = kept.unsent(tasks.read(state, slug))
    sender = made.sender_of(claude)
    done: list[str] = []
    for ask in unsent:
        taken = send.sent(inbox, (state, slug), ask, sender, clock.now())
        done.append(taken.id)
    return tuple(done)


def show(folder: Path, slug: str, inbox: Plannotator, claude: str | None) -> Shown:
    """What of the task's asks waits for the session, after the effects due and the send of
    each ask with no receipt."""
    state = places.workspace(folder).state
    record = release.checked(state, slug)
    notes = old_notes.kept_of(places.task_folder(state, slug))
    if kept.unsent(record) or kept.read_now(record) or notes:
        inboxes.running(inbox)
    failed = due.ran(state, slug, inbox)
    sent = sent_now(state, slug, inbox, claude)
    record = tasks.read(state, slug)
    return Shown(
        asks=tuple(map(listed, record.task.asks)),
        sent=sent,
        replies=replies.unhandled(
            inbox, late_listed.scanned(record, inbox), record.task.heard
        ),
        waits=waits.unasked(record.task),
        due=failed,
        old=old_listed.read(
            (places.task_folder(state, slug), slug), record.task.heard, inbox
        )
        if notes
        else (),
    )
