"""`lem ask took SLUG --inbox REPLY_ID`: the owner's answers in the Inbox, read from the Inbox's
record of each question of the task's asks by `MESSAGE/KEY` (`read_thread`), never from the
reply's text (`docs/plans/2026-12-04-questions-on-plannotator.md`, "One answer, wherever it
comes from"; decision 4 of the plan's ladder).

The reply names the thread the session was woken for. The command gives the owner's own words in
every reply of his in the thread after an ask's message that no `took` handled, in their order,
for the session's read; a reply is handled for an ask once an answer of it is recorded, but for a
reply that carried an answer Lem could not read (`unread`: his words with the line of `lem ask
took --typed` that takes them, any other fault with its why alone): it stays unhandled while a
read of the thread gives that fault, so `lem ask show` lists it until the session took his words
(`docs/plans/2026-12-04-ask-answers-never-lost.md`, decision 4). His pick for a question
answered or withdrawn before records nothing and says the answer on record once: the question
keeps that reply as read, and a take that recorded no answer hands only such a reply, never
another of his replies (`docs/plans/2026-12-04-answered-reply-clears.md`, criterion 2).
Each answer keeps the moment the Inbox took the reply that sent it (`Answer.sent_at`, the
`created_at` of the reply its question names), so two answers that one take reads each keep their
own reply's time, which the weekly digest's count of his waits reads (`addons/inbox/waited.py`).
The criteria's ask takes his answer by the criteria's rule (`criteria_took.py`): his yes only with
a Yes and no note anywhere, so a note in one reply is read before a Yes in a later one can approve.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.app.asks import criteria_read, criteria_took, inbox_read, inbox_thread, taking
from lem.app.asks.took_out import Note, Took
from lem.app.tasks import release
from lem.kernel import clock
from lem.model.asks import answering, made, page_end
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator import Plannotator
    from lem.ports.plannotator_threads import ThreadMessage
    from lem.records.asks import Ask


@dataclass(frozen=True, kw_only=True, slots=True)
class Taking:
    """A take of the owner's answers in the Inbox: the task, the port, his replies that no
    `took` handled, and the moment the Inbox took each message of the task's threads, by its
    id, which each answer keeps as the moment of the reply that sent it (`Answer.sent_at`)."""

    where: criteria_took.Where
    unhandled: inbox_thread.Replies
    taken_at: inbox_thread.Dates

    def handled(self, ask: Ask, read: inbox_read.InboxRead) -> tuple[str, ...]:
        """The replies that come after the ask's message, which an answer of it handles, but
        each that carried an answer `read` could not read."""
        faulted = {one.reply for one in read.faults}
        after = (one.id for one in self.unhandled if ask.id in one.asks)
        return tuple(one for one in after if one not in faulted)

    def step(self, ask: Ask, read: inbox_read.InboxRead) -> taking.Step:
        """The step that records the answers `read` on `ask`, each with the moment the Inbox
        took the reply that sent it."""
        picks = read.dated(self.taken_at)
        came = ("inbox", clock.now(), None)
        return taking.answered(picks, came, self.handled(ask, read))


def criteria_of(now: Taking, ask: Ask, message: ThreadMessage) -> Took:
    """His answer to the criteria's ask, by the criteria's rule, while it waits."""
    if not made.waiting(ask):
        return Took(task=now.where.slug)
    read = criteria_read.of_inbox(ask, message, now.unhandled)
    return criteria_took.took(now.where, ask, read, "inbox")


def held_of(ask: Ask, read: inbox_read.InboxRead) -> tuple[str, ...]:
    """Each question of `ask` that waits, by its key `ASK/N`, whose answer in the Inbox is the
    owner's own words, which Lem cannot read as an option and the session takes."""
    worded = {one.number for one in read.faults if one.typed is not None}
    return tuple(
        answering.key_of(ask, one)
        for one in ask.questions
        if one.state == answering.OPEN and one.number in worded
    )


def one_ask(now: Taking, ask: Ask, message: ThreadMessage) -> Took:
    """What the Inbox holds for one ask, recorded."""
    if ask.criteria is not None:
        return criteria_of(now, ask, message)
    read = inbox_read.read_ask(ask, message)
    step = now.step(ask, read)
    state = places.workspace(now.where.folder).state
    done = taking.wrote(state, now.where.slug, ask.id, step)
    return Took(
        task=now.where.slug,
        recorded=done.recorded,
        before=done.before,
        waiting=page_end.waiting(done.ask),
        unread=read.told(now.where.slug, ask.id),
        held=held_of(ask, read),
    )


def merged(slug: str, parts: list[Took], notes: tuple[Note, ...]) -> Took:
    """The parts of each ask as one, with his notes first."""
    criteria = next((one.criteria for one in parts if one.criteria), None)
    noted = (note for one in parts for note in one.notes)
    return Took(
        task=slug,
        recorded=tuple(taken for one in parts for taken in one.recorded),
        before=tuple(taken for one in parts for taken in one.before),
        waiting=tuple(key for one in parts for key in one.waiting),
        notes=tuple(dict.fromkeys((*notes, *noted))),
        unread=tuple(fault for one in parts for fault in one.unread),
        held=tuple(key for one in parts for key in one.held),
        criteria=criteria,
    )


def took(
    folder: Path, slug: str, reply_id: str | None, plannotator: Plannotator
) -> Took:
    """Take the owner's answers the Inbox holds for the task's asks, after his reply
    `reply_id`, or every one with no reply named, as his "go alone" takes them before Lem
    takes his questions (`app/tasks/alone_acts.py`)."""
    state = places.workspace(folder).state
    read = inbox_thread.read(state, release.checked(state, slug), reply_id, plannotator)
    where = criteria_took.Where(folder=folder, slug=slug, plannotator=plannotator)
    now = Taking(where=where, unhandled=read.unhandled, taken_at=read.taken_at)
    parts = [one_ask(now, *pair) for pair in read.messages]
    return taking.settled(state, slug, plannotator, merged(slug, parts, read.notes))
