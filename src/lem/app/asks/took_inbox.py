"""`lem ask took SLUG --inbox REPLY_ID`: the owner's answers in the Inbox, read from the Inbox's
record of each question of the task's asks by `MESSAGE/KEY` (`read_thread`), never from the
reply's text (`docs/plans/2026-12-04-questions-on-plannotator.md`, "One answer, wherever it
comes from"; decision 4 of the plan's ladder).

The reply names the thread the session was woken for. The command gives the owner's own words in
every reply of his in the thread after an ask's message that no `took` handled, in their order,
for the session's read: after an ask that waits, every such reply, and after an ask none of whose
questions waits, but the criteria's, only his late answer to it, the reply `lem ask show` lists
(`late_listed.owed`), which the take then keeps as read, so his words in it come once. A reply is
handled for an ask once an answer of it is recorded, but for a reply that carried an answer Lem
could not read (`unread`: his words with the line of `lem ask took --typed` that takes them, any
other fault with its why alone): it stays unhandled while a read of the thread gives that fault,
so `lem ask show` lists it until the session took his words
(`docs/plans/2026-12-04-ask-answers-never-lost.md`, decision 4). His pick for a question
answered or withdrawn before records nothing and says the answer on record once: the question
keeps that reply as read, and a take that recorded no answer hands only such a reply, never
another of his replies (`docs/plans/2026-12-04-answered-reply-clears.md`, criterion 2).
Each answer keeps the moment the Inbox took the reply that sent it (`Answer.sent_at`, the
`created_at` of the reply its question names), so two answers that one take reads each keep their
own reply's time.
The criteria's ask takes his answer by the criteria's rule (`criteria_took.py`): his yes only with
a Yes and no note anywhere, so a note in one reply is read before a Yes in a later one can approve.
A moved ask that carries the criteria's question beside others (`model/asks/moved.py`) gives that
question alone to the criteria's rule, and its other questions are taken as any ask's.
His words that ask for an explainer of the page record no answer: the take keeps the reply as read
on that question, which still waits, hands the reply, and gives the question as one that asks for
an explainer (`Took.explain`; `model/asks/explain_asked.py`).
"""

from dataclasses import dataclass
from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.asks import criteria_read, criteria_took, inbox_read, inbox_thread, taking
from lem.app.asks.took_out import Note, Took
from lem.app.tasks import release
from lem.kernel import clock
from lem.model.asks import (
    answering,
    explain_asked,
    made,
    mockup_end,
    moved_criteria,
    page_end,
)
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.asks import picked, unread
    from lem.ports.plannotator import Plannotator
    from lem.ports.plannotator_threads import ThreadMessage
    from lem.records.asks import Ask
    from lem.records.task import Task

# The Inbox's answers to an ask, and whether the Inbox still holds its question open.
type Versioned = tuple[inbox_read.InboxRead, bool]
# The Inbox's answers to an ask, and the step that records them.
type Stepped = tuple[inbox_read.InboxRead, taking.Step]


@dataclass(frozen=True, kw_only=True, slots=True)
class Taking:
    """A take of the owner's answers in the Inbox: the task, the port, his replies that no
    `took` handled, the moment the Inbox took each message of the task's threads, by its
    id, which each answer keeps as the moment of the reply that sent it (`Answer.sent_at`), and
    the task's record as the take read it."""

    where: criteria_took.Where
    unhandled: inbox_thread.Replies
    taken_at: inbox_thread.Dates
    task: Task

    def handled(self, ask: Ask, read: inbox_read.InboxRead) -> tuple[str, ...]:
        """The replies that come after the ask's message, which an answer of it handles, but
        each that carried an answer `read` could not read."""
        faulted = {one.reply for one in read.faults}
        after = (one.id for one in self.unhandled if ask.id in one.asks)
        return tuple(one for one in after if one not in faulted)

    def step(self, ask: Ask, read: inbox_read.InboxRead) -> taking.Step:
        """The step that records the answers `read` on `ask`, each with the moment the Inbox
        took the reply that sent it, and keeps each of his requests for an explainer as
        read."""
        picks = read.dated(self.taken_at)
        came = ("inbox", clock.now(), None)
        handled = self.handled(ask, read)
        answered = taking.answered(picks, came, handled)
        return partial(explain_asked.step_with, answered, read.explain, handled)

    def notes_on(self, ask: Ask, read: inbox_read.InboxRead) -> tuple[Note, ...]:
        """His notes on the version `ask` shows: his words in the answer's box with no pick,
        then his own words in each reply after its message that no `took` handled."""
        typed = (
            Note(reply=one.reply, words=one.words) for one in read.faults if one.words
        )
        mine = (one for one in self.unhandled if ask.id in one.asks)
        replied = (note for one in mine for note in inbox_thread.reply_notes(one))
        return (*typed, *replied)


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
    """What the Inbox holds for one ask, recorded: by the criteria's rule for its question
    that the criteria's wait answers, and as any ask's for the others."""
    if ask.criteria is None:
        return questions_of(now, ask, message)
    criteria = criteria_of(now, moved_criteria.criteria_view(now.task, ask), message)
    others = moved_criteria.apart(now.task, ask)
    if not others:
        return criteria
    rest = replace(
        ask, questions=tuple(one for one in ask.questions if one.number in others)
    )
    return merged(now.where.slug, [criteria, questions_of(now, rest, message)], ())


def told_of(
    slug: str, ask: Ask, read: inbox_read.InboxRead, bare: picked.Pick | None
) -> tuple[unread.Unread, ...]:
    """The faults of the version `ask`'s answer that the session reads: each of `read` but his
    words, which the version's rule reads as his notes, and his bare "Change it" `bare` on the
    question that waits (`mockup_end.unnoted`) of the task `slug`."""
    faults = tuple(one for one in read.faults if one.typed is None)
    if bare is None or ask.questions[0].state != answering.OPEN:
        return faults
    return (*faults, mockup_end.unnoted(ask, slug, bare))


def version_of(now: Taking, ask: Ask, read: inbox_read.InboxRead) -> Versioned:
    """The Inbox's answer to the version `ask` shows, read by the version's rule
    (`mockup_end.read`): his notes with no pick are "Change it", his words in the answer's box
    among them, and his bare "Change it" on the question that waits is a fault the session
    reads (`told_of`); and whether the Inbox still holds its question open, which Lem withdraws
    then."""
    notes = now.notes_on(ask, read)
    pick = read.picks[0] if read.picks else None
    reply = notes[-1].reply if notes else None
    taken = mockup_end.read(
        ask.questions[0], pick, tuple(one.words for one in notes), reply
    )
    versioned = inbox_read.InboxRead(
        picks=() if taken is None else (taken,),
        faults=told_of(now.where.slug, ask, read, pick if taken is None else None),
        explain=read.explain,
    )
    return versioned, pick is None and taken is not None


def step_of(now: Taking, ask: Ask, message: ThreadMessage) -> Stepped:
    """The Inbox's answers to the questions of `ask`, and the step that records them: as any
    ask's, or by the version's rule for the ask of a version (`Ask.mockup`), with the withdrawal
    of the question the Inbox still holds open after his notes with no pick."""
    read = inbox_read.read_ask(ask, message)
    if ask.mockup is None:
        return read, now.step(ask, read)
    read, held_open = version_of(now, ask, read)
    step = now.step(ask, read)
    if held_open:
        step = partial(mockup_end.withdrawn, step, clock.now())
    return read, step


def questions_of(now: Taking, ask: Ask, message: ThreadMessage) -> Took:
    """What the Inbox holds for the questions of `ask`, recorded as any ask's, or by the
    version's rule for the ask of a version."""
    read, step = step_of(now, ask, message)
    state = places.workspace(now.where.folder).state
    done = taking.wrote(state, now.where.slug, ask.id, step)
    return Took(
        task=now.where.slug,
        recorded=done.recorded,
        before=done.before,
        waiting=page_end.waiting(done.ask),
        unread=read.told(now.where.slug, ask.id),
        held=held_of(ask, read),
        explain=explain_asked.keys_of(ask.id, read.explain),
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
        explain=tuple(key for one in parts for key in one.explain),
    )


def took(
    folder: Path, slug: str, reply_id: str | None, plannotator: Plannotator
) -> Took:
    """Take the owner's answers the Inbox holds for the task's asks, after his reply
    `reply_id`, or every one with no reply named."""
    state = places.workspace(folder).state
    record = release.checked(state, slug)
    read = inbox_thread.read(record, reply_id, plannotator)
    now = Taking(
        where=criteria_took.Where(folder=folder, slug=slug, plannotator=plannotator),
        unhandled=read.unhandled,
        taken_at=read.taken_at,
        task=record.task,
    )
    parts = [one_ask(now, *pair) for pair in read.messages]
    return taking.settled(state, slug, plannotator, merged(slug, parts, read.notes))
