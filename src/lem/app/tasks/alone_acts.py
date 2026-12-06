"""The acts around the one write of the owner's word on a task
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 1; `alone_one.py`).

Before the write, "go alone" and the sweep of "busy" take his replies in the task's threads, as
`lem ask took --inbox` does (`app/asks/took_inbox.py`): an answer he sent before Lem acts is his
answer, also one sent after the word (decision 12 of the task). His own words for a choice
question, which Lem cannot read as an option, are his answer too: the write leaves that question
open, and the take gives the session the line that takes his words. So is a note of his on the
criteria's ask, which the criteria's rule leaves to the session's read (`criteria_rule.reading`
gives `note`): the write leaves that ask open, and the word's result names each reply that
carries the note, which `lem ask took SLUG --inbox REPLY` gives again while the ask waits
(`docs/plans/2026-12-06-criteria-note-survives-go-alone.md`, task 1). After the write, the
withdrawals it put due run, and a word said outside the task's live session wakes it with `lem:
SLUG owner`; a wake the terminal does not take goes on record, and the board's server sends it
again (`app/sessions/owner_wake.py`). A word that cleared the stop of a task that waits at its
plan (`planned`) opens its session when none carries it, as the owner's build does
(`stages/start.md`, "His word to build"): nothing else builds the task
(`docs/plans/2026-12-06-later-go-alone-runs-to-a-pull-request.md`, review 1, finding 1).

The sweep of "busy" takes his replies through `alone_unanswered.py`, where a read that gives no
answer leaves that task with why, and every word wakes the session through it, where a wake that
gives no answer is said on the word's result
(`docs/plans/2026-12-06-busy-line-names-what-was-left.md`, task 1).
"""

from typing import TYPE_CHECKING

from lem.app.asks import due, took_inbox
from lem.app.sessions import log, owner_wake, waking
from lem.app.tasks import release
from lem.model.asks import answering, kept
from lem.model.task import alone_word
from lem.records.base import Frozen

if TYPE_CHECKING:
    from datetime import datetime

    from lem.app.asks.took_out import Took
    from lem.app.sessions.here import Here
    from lem.app.tasks.alone_reach import Reach
    from lem.records.record import Record

# The line of a note of the owner's on the criteria, which waits for the session's read.
NOTE_WAITS = "the owner's note on the criteria waits for the session: {taken}"
TAKE = "lem ask took {slug} --inbox {reply} gives his words"
SHOW = "lem ask show {slug} lists his reply"


class Roused(Frozen, frozen=True, kw_only=True):
    """The wake after the write: whether the task's live session got `lem: SLUG owner`, why
    its wake gave no answer, when it gave none (`unwoken`), and whether a session was opened for
    it."""

    woke: bool = False
    unwoken: str | None = None
    opened: bool = False


class Replies(Frozen, frozen=True, kw_only=True):
    """The owner's replies taken before the write: each answer recorded, in one line; each
    answer Lem could not read, with the line that takes his words; the questions, by their
    keys `ASK/N`, whose answer is his own words, which the write leaves open; and the line of
    his note on the criteria, when one waits for the session's read."""

    answers: tuple[str, ...] = ()
    unread: tuple[str, ...] = ()
    held: frozenset[str] = frozenset()
    criteria: str | None = None


def criteria_line(slug: str, replies: tuple[str, ...]) -> str:
    """The line of his note on the criteria, with the command that gives his words in each
    reply `replies` names."""
    commands = [TAKE.format(slug=slug, reply=one) for one in replies]
    taken = "; ".join(commands) or SHOW.format(slug=slug)
    return NOTE_WAITS.format(taken=taken)


def noted(record: Record, took: Took) -> tuple[frozenset[str], str | None]:
    """The questions of the criteria's ask, by their keys `ASK/N`, that his note on the
    criteria leaves open for the session's read, and the line that says so; none and no line
    when no note of his on the criteria waits."""
    said = took.criteria
    if said is None or said.reading != "note":
        return frozenset(), None
    bound = (
        ask
        for ask in record.task.asks
        if ask.criteria is not None and ask.criteria.question == said.question
    )
    keys = frozenset(
        answering.key_of(ask, one)
        for ask in bound
        for one in ask.questions
        if one.state == answering.OPEN
    )
    return keys, criteria_line(record.task.slug, said.replies)


def answered(reach: Reach, record: Record) -> Replies:
    """Take the owner's answers in the task's threads, when a question the Inbox took still
    waits."""
    if not kept.read_now(record):
        return Replies()
    checkout = reach.here.where.checkout
    took = took_inbox.took(checkout, record.task.slug, None, reach.inbox)
    keys, line = noted(record, took)
    return Replies(
        answers=tuple(one.line() for one in took.recorded),
        unread=took.unread,
        held=frozenset((*took.held, *keys)),
        criteria=line,
    )


def before(reach: Reach, slug: str, word: alone_word.Word) -> Replies:
    """What runs before the write: the check of the task, the refusal of "go alone" on a task
    whose merge went its way, before anything is read in the Inbox, and the take of the owner's
    answers."""
    record = release.checked(reach.here.where.state, slug)
    refusal = alone_word.refused(record) if word.said == alone_word.ALONE else None
    if refusal is not None:
        raise refusal
    if word.said == alone_word.WITH_ME:
        return Replies()
    return answered(reach, record)


def ran(reach: Reach, saved: Record) -> tuple[str, ...]:
    """Run the effects the task's asks owe after the write; each that failed and stays due."""
    if not any(ask.due for ask in saved.task.asks):
        return ()
    return due.ran(reach.here.where.state, saved.task.slug, reach.inbox)


def woken(here: Here, slug: str, now: datetime) -> tuple[bool, str | None]:
    """Wake the task's live session with `lem: SLUG owner`, unless the word was said in it:
    whether it got the line, and the terminal's words when it did not take the wake, which is on
    record as missed and is no wake."""
    return owner_wake.woken(here, slug, now)


def roused(here: Here, saved: Record, stop: alone_word.Stop, now: datetime) -> Roused:
    """After the write `saved`: the task's live session woken, unless the word was said in
    it; and when the word cleared the stop of a task that waits at its plan, a session opened
    when none carries it."""
    slug = saved.task.slug
    if not (stop.cleared and saved.task.status == "planned"):
        woke, unwoken = woken(here, slug, now)
        return Roused(woke=woke, unwoken=unwoken)
    newest = log.newest_open(log.read(here.folder(slug)))
    if newest is not None and log.same(newest.session, here.caller):
        return Roused()
    made = waking.wake(here, slug, "owner", None, now)
    return Roused(woke=made.woke, opened=made.opened)
