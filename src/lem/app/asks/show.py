"""`lem ask show SLUG`: what of the task's asks waits for the session, which every session of the
task runs at its start and on a wake. It runs each effect an answer owes that is still due
(`due.py`), and sends each ask of the Inbox that has no receipt (`kept.unsent`: never one that
waits in the session) as the session that runs it, with the ask's stored idempotency key, and
records that session as its sender. List open keys, unhandled replies and late answers. Include
the move's line and a mockup's version, answer and note so a new session can act on them. With
no ask that waits, it reads the threads for late answers only when the Inbox runs. It also
lists each note of the release before that Lem's board server keeps in the task's thread for
the interview's or the criteria's hold, with the owner's replies to it, and marks it read, so
that the server withdraws it (`old_listed.py`): the session takes his words there first, as his
answer to the wait the note names, and asks nothing again that he answered there. It is the one
place a session hears his replies to a question of the start again while it holds no intent
(`again_picks.py`), a pick of Start again with the line `lem task again SLUG --reply ID`, never a
reply for `lem ask took`, and his other words once for the task; it notes each it listed, with the
session, in the task's record, so that the server wakes that session no more for it.
"""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.asks import due, late_listed, old_listed, old_notes, replies, send
from lem.app.asks import inbox as inboxes
from lem.app.criteria import stopped, where
from lem.app.decisions.writing import updated
from lem.app.owner import asked
from lem.app.tasks import again_file, again_picks, release
from lem.kernel import clock
from lem.model.asks import kept, made, mockup_end, moved_line, waits
from lem.model.criteria import digest
from lem.records.again import HeardPick
from lem.records.ask_steps import PageAnswer
from lem.records.asks import Ask, CriteriaWait, Kind
from lem.records.base import Frozen
from lem.store import tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator import Inbox, Plannotator
    from lem.records.record import Record


class Listed(Frozen, frozen=True, kw_only=True):
    """One ask with the keys that wait, its thread, criteria wait and the line for a move
    (`model/asks/moved_line.py`). Keep the mockup version, answer and note so the next session
    can act on them after a handover, and the version to put again (`mockup_end.again`).
    """

    id: str
    kind: Kind
    thread: str | None = None
    waiting: int
    open: tuple[str, ...] = ()
    criteria: CriteriaWait | None = None
    page_answer: PageAnswer | None = None
    say: str | None = None
    mockup: str | None = None
    answer: str | None = None
    note: str | None = None
    again: str | None = None


class Shown(Frozen, frozen=True, kw_only=True):
    """The task's asks, those this command sent, the owner's replies no `took` handled, the
    waits no ask carries, each effect an answer owes that did not run and stays due, the notes
    of the release before that the server keeps, with his replies to each, and his replies to
    the start again's questions, a pick with the line `lem task again SLUG --reply ID`."""

    asks: tuple[Listed, ...]
    sent: tuple[str, ...]
    replies: tuple[replies.Reply, ...]
    waits: tuple[waits.Wait, ...]
    due: tuple[str, ...] = ()
    old: tuple[old_listed.Listed, ...] = ()
    again: tuple[again_picks.Pick, ...] = ()


def saved(ask: Ask, record: Record, sheet: Path) -> PageAnswer | None:
    """A page can end before the session records the owner's correction. Offer it
    again only for the open question on the text he saw."""
    if ask.criteria is None:
        return None
    page = asked.correction(record.task, ask)
    if page is None or not sheet.is_file():
        return None
    mark = digest.shown(sheet.read_bytes())
    if mark == ask.criteria.shown and stopped.page_mark(record, "owner") in {
        None,
        mark,
    }:
        return page.said
    return None


def again_line(slug: str, mockup: str) -> str:
    """The line of the version `mockup`, whose card a take withdrew, to put again."""
    again = mockup_end.AGAIN.format(slug=slug, mockup=mockup)
    return f"Lem withdrew the card of {mockup}, whose answer answered nothing: {again}"


def listed(
    ask: Ask, answer_on_page: PageAnswer | None, again: tuple[str, str | None]
) -> Listed:
    """The ask as the command lists it, with `again`, the task's slug and the version to put
    again (`mockup_end.again`) or None, and its line in `say`."""
    keys = tuple(
        f"{ask.id}/{question.number}"
        for question in ask.questions
        if question.state == "open"
    )
    version = mockup_end.is_version(ask)
    answer = ask.questions[0].answer if version and ask.questions else None
    slug, mockup = again
    return Listed(
        id=ask.id,
        kind=ask.kind,
        thread=ask.receipt.url if ask.receipt else None,
        waiting=len(keys),
        open=keys,
        criteria=ask.criteria,
        page_answer=answer_on_page,
        say=again_line(slug, mockup) if mockup else moved_line.line_of(ask),
        mockup=ask.mockup if version else None,
        answer=answer.words if answer else None,
        note=answer.note if answer else None,
        again=mockup,
    )


def asks_of(record: Record, sheet: Path) -> tuple[Listed, ...]:
    """Each ask of the task as the command lists it. This is the one place that sees the asks
    whole, so it decides for each whether a later ask shows its version again
    (`mockup_end.again`)."""
    asks = record.task.asks
    slug = record.task.slug
    return tuple(
        listed(
            ask,
            saved(ask, record, sheet),
            (slug, mockup_end.again(ask, asks[index + 1 :])),
        )
        for index, ask in enumerate(asks)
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
    here = where.here_of(folder, slug)
    record = release.checked(here.workspace.state, slug)
    notes = old_notes.kept_of(here.folder)
    if kept.unsent(record) or kept.read_now(record) or notes:
        inboxes.running(inbox)
    failed = due.ran(here.workspace.state, slug, inbox)
    sent = sent_now(here.workspace.state, slug, inbox, claude)
    record = here.read()
    return Shown(
        asks=asks_of(record, here.sheet),
        sent=sent,
        replies=replies.unhandled(
            inbox,
            late_listed.scanned(record, inbox),
            record.task.heard,
            again_file.questions(here.workspace.state, slug),
        ),
        waits=waits.unasked(record.task),
        due=failed,
        old=old_of(here, record, inbox) if notes else (),
        again=picked_now(here.workspace.state, slug, inbox, claude),
    )


def old_of(
    here: where.Here, record: Record, inbox: Plannotator
) -> tuple[old_listed.Listed, ...]:
    """Each note of the release before that the server keeps for the task of `record`, with
    the owner's replies to it but those Lem 0.4.26 took and those to the start again alone."""
    slug = record.task.slug
    skips = (record.task.heard, again_file.questions(here.workspace.state, slug))
    return old_listed.read((here.folder, slug), skips, inbox)


def noted(record: Record, picks: tuple[HeardPick, ...]) -> Record:
    """`record` with each pick of `picks` that it does not note yet among its heard ones."""
    task = record.task
    new = tuple(pick for pick in picks if pick not in task.again_heard)
    if not new:
        return record
    heard = replace(task, again_heard=(*task.again_heard, *new))
    return replace(record, task=heard)


def picked_now(
    state: Path, slug: str, inbox: Plannotator, claude: str | None
) -> tuple[again_picks.Pick, ...]:
    """His replies to the start again's questions: each pick of Start again on the newest
    question, each replaced pick that the session `claude` did not hear, and his other words
    that no session heard (`again_picks.heard`); each noted as heard by `claude` in the task's
    record. None once the start again holds an intent or the task ended."""
    task = tasks.read(state, slug).task
    if not again_picks.waits(task, again_file.read_in(state, slug)):
        return ()
    inboxes.running(inbox)
    picks = tuple(
        pick
        for pick in again_picks.read(state, slug, inbox)
        if (pick.run and not pick.replaced)
        or not again_picks.heard(pick, task.again_heard, claude)
    )
    if picks and claude:
        heard = tuple(HeardPick(reply=pick.reply, session=claude) for pick in picks)
        updated(state, slug, partial(noted, picks=heard))
    return picks
