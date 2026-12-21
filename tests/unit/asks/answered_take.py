"""The rows of the table test `inbox` for an answered task whose session is gone: the board's
server takes the owner's pick of the task's choice from his Inbox, puts it on the task's record,
and sends one note in the task's thread that asks nothing; it takes nothing while a session still
carries the task, nothing of a withdrawn choice, and nothing while it cannot read the thread.

Each row runs looks of the server at the tasks' asks (`addons/inbox/asks.py`, `acted`) with the
fake Inbox as the look's port and disposable records. The fake here can also lose the receipt of
its next send, make the next write of a record fail after its next send, and spend the look's
time at its read of one thread. The server's own call of the Inbox fails a row that reaches it.
The rows `answered-agent-*` make the look's session from the terminal's entry (`session_of`).
"""

import dataclasses
import math
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import timedelta
from functools import partial
from typing import TYPE_CHECKING

import httpx
import pytest
from msgspec.structs import replace

from fakes import inbox as inbox_wire
from fakes.plannotator import FakePlannotator
from fakes.records import MOMENT
from lem.addons.inbox import asks as server_asks
from lem.addons.inbox import client, replies
from lem.addons.inbox import records as server_records
from lem.addons.inbox.delivery import Delivery
from lem.addons.inbox.messages import Door
from lem.app.asks import close, put, recorded
from lem.app.decisions.writing import updated
from lem.app.owner import sessions as owner_sessions
from lem.app.sessions import agents, listing, opening
from lem.kernel.errors import Refusal
from lem.model.owner import waiting
from lem.model.owner.looks import Look, Session
from lem.ports.plannotator_threads import ThreadAnswer
from lem.store import places, tasks
from unit.asks import world
from unit.sessions.terminal import with_caller
from unit.sessions.world import here_of

if TYPE_CHECKING:
    from collections.abc import Callable, Generator
    from datetime import datetime
    from pathlib import Path

    from lem.ports.plannotator_inbox import Message
    from lem.ports.plannotator_inbox import Sent as InboxSent
    from lem.ports.plannotator_threads import Thread
    from lem.records.asks import Ask
    from lem.records.record import Record

type Row = Callable[[Path], None]

# The answered tasks, and a task whose session lives, in their folder order.
SLUG = "why-export-is-slow"
SECOND = "why-import-is-slow"
LIVELY = "zip-note"
# The Claude Code id of the live session of a task.
LIVE = "c-live"
LATER = MOMENT + timedelta(minutes=5)
OPEN = Door(running=True, url="http://127.0.0.1:19080")
FIX = "Fix it now"
# His own words in the thread, before his pick and after it.
NOTE = "Only change the CSV export."
AFTER = "Keep the old columns of the CSV."
# The choice the investigation's report leaves the owner, which its session puts in his Inbox.
CHOICE = """# Why the export is slow

:::question
Fix it now, or keep it as a backlog item?

The export of the notes runs one query for each note.

1. The owner exports the 3,000 notes of December.
2. The export waits 40 seconds on 3,000 queries.

- [ ] Fix it now — pro: the export ends in seconds; cost: a new task now
- [ ] Keep it as a backlog item — pro: no work now; cost: the export stays slow

Recommended: Fix it now
Why: the owner exports the notes every day.
:::
"""


@dataclass
class TakingInbox(FakePlannotator):
    """The fake Inbox, which loses the receipt of its next `lose` sends after it posts them,
    makes the record at `breaks` unreadable after its next send, and spends the time of the
    look `delivery` when it reads the thread `spend_at`."""

    lose: int = 0
    breaks: Path | None = None
    kept: bytes = b""
    spend_at: str | None = None
    delivery: Delivery | None = None

    def send(self, message: Message) -> InboxSent:
        sent = super().send(message)
        if self.breaks is not None:
            self.kept = self.breaks.read_bytes()
            self.breaks.write_bytes(b"not a record\n")
            self.breaks = None
        if self.lose:
            self.lose -= 1
            raise Refusal(
                "plannotator-inbox-call",
                "plannotator inbox call send_message gave no receipt",
                "read Plannotator's words",
            )
        return sent

    def thread(self, thread_id: str) -> Thread:
        look = self.delivery
        if thread_id == self.spend_at and look is not None:
            look.service = dataclasses.replace(look.service, until=-math.inf)
        return super().thread(thread_id)

    def restored(self, path: Path) -> None:
        """The record `path` as it was before the send that broke it."""
        path.write_bytes(self.kept)


@contextmanager
def server(checkout: Path) -> Generator[client.Inbox]:
    """The server's own call of the Inbox, which no row reaches: the look reads the threads and
    sends through the port it gives the asks."""

    def nowhere(sent: httpx.Request) -> httpx.Response:
        pytest.fail(f"the look called the server's Inbox: {sent.content!r}")

    transport = httpx.MockTransport(inbox_wire.answering(nowhere))
    with httpx.Client(transport=transport) as http:
        yield client.Inbox(opened=OPEN, cwd=checkout, http=http, until=math.inf)


def no_prepare(wait: server_records.Wait) -> server_records.Entry:
    """A look of the asks prepares no message of a row."""
    pytest.fail(f"the look prepared a message for {wait.key}")


def woke_none(slug: str) -> bool:
    """A look of an answered task wakes no session."""
    pytest.fail(f"the look woke {slug}")


def looked(
    checkout: Path,
    port: TakingInbox,
    sessions: dict[str, Session],
    wake: Callable[[str], bool] = woke_none,
    live: dict[str, str] | None = None,
) -> list[str]:
    """One look of the server at the tasks `sessions` names, in their order, each read again
    with its session: the look's problem lines."""
    state = checkout / places.STATE
    looks = tuple(
        Look(record=tasks.read(state, slug), session=session)
        for slug, session in sessions.items()
    )
    with server(checkout) as service:
        delivery = Delivery(
            state=state,
            now=LATER,
            service=service,
            wake=wake,
            prepare=no_prepare,
            saved=server_records.Record(),
        )
        port.delivery = delivery
        server_asks.acted(delivery, port=port, looks=looks, live=live or {})
    return delivery.problems


def gone() -> Session:
    """A session of the task that Lem no longer counts as its carrier."""
    return Session(live=False, since=MOMENT, gone=True)


def carrying(*, live: bool) -> Session:
    """A session that still carries the task: live, or listed while the terminal does not tell
    whether its agent runs."""
    return Session(live=live, since=MOMENT, gone=False)


def from_terminal(*, opened: datetime, agent: bool | None) -> Session:
    """The look's session of the task at `LATER`, as `session_of` makes it from the terminal's
    entry: a drawn pane opened at `opened`, in which an agent runs, ended (False), or is not
    reported yet (None)."""
    entry = listing.Listed(
        task=SLUG,
        session="s-1",
        name=SLUG,
        phase=None,
        opened_in="shop",
        why="new",
        since=opened,
        workspace=None,
        live=True,
        agent=agent,
        selected=False,
        closed=None,
        unanswered=False,
        unheard=None,
        sign=None,
        shell=False,
        signs=False,
        turn=None,
        ended=None,
        limit=None,
    )
    found = owner_sessions.session_of(entry, MOMENT, None, known=True, now=LATER)
    assert found is not None
    return found


def ended(record: Record) -> Record:
    """The task moved to answered, as `lem task move SLUG answered` leaves it."""
    return replace(record, task=replace(record.task, status="answered", hold=None))


def answered_choice(checkout: Path, fake: TakingInbox, slug: str = SLUG) -> Ask:
    """The task `slug` investigated, its report beside it, its choice put in its Inbox thread by
    the session `world.SESSION`, and the task answered: the ask as the record holds it."""
    world.inbox_task(checkout, slug)
    report = world.folder_of(checkout, slug) / "investigation.md"
    report.write_text("# Why the export is slow\n", encoding="utf-8")
    path = world.ask_file(checkout.parent / "session" / slug, CHOICE)
    named = world.explainer(checkout, slug)
    asked = recorded.Asked(path=path, claude=world.SESSION, explainer=named)
    assert isinstance(put.put(checkout, slug, asked, fake), put.Put)
    updated(checkout / places.STATE, slug, ended)
    return world.ask_of(checkout, slug)


def started(tmp_path: Path) -> tuple[Path, TakingInbox, Ask]:
    """The answered task of `SLUG` in a fresh workspace: its checkout, its Inbox and its ask."""
    checkout = world.workspace(tmp_path / "shop")
    fake = TakingInbox(session=world.SESSION)
    return checkout, fake, answered_choice(checkout, fake)


def picked(fake: TakingInbox, ask: Ask) -> str:
    """The owner's pick of `FIX` on the choice of `ask` in its thread: his reply's id."""
    receipt = ask.receipt
    assert receipt is not None
    name = f"{receipt.message_id}/q-1"
    answer = ThreadAnswer(selected=(FIX,))
    return fake.owner_answers(receipt.thread_id, {name: answer}, FIX)


def said(fake: TakingInbox, ask: Ask, words: str) -> None:
    """The owner's words in the thread of `ask`, which pick nothing."""
    receipt = ask.receipt
    assert receipt is not None
    fake.owner_reply(receipt.thread_id, words)


def took_his_pick(
    fake: TakingInbox, checkout: Path, reply: str, slug: str = SLUG
) -> None:
    """His pick is on the task's record, from the Inbox, with his reply and its moment; the
    task is still answered, and its choice gives no row."""
    record = world.read(checkout, slug)
    question = record.task.asks[-1].questions[0]
    answer = question.answer
    assert answer is not None
    at = next(one.created_at for _, one in fake.posts if one.id == reply)
    assert (question.state, answer.source) == ("answered", "inbox")
    assert (answer.picked, answer.reply, answer.sent_at) == ((FIX,), reply, at)
    assert record.task.status == "answered"
    assert waiting.choice_rows(Look(record=record)) == ()


def one_note(fake: TakingInbox, ask: Ask, slug: str = SLUG) -> str:
    """The one message Lem sent in the thread of `ask` after it, under a key of the ask: it
    asks nothing, and carries his pick and the path of the task's report. Its body."""
    receipt = ask.receipt
    assert receipt is not None
    notes = [
        message
        for sent, message in fake.messages
        if sent.thread_id == receipt.thread_id and sent.message_id != receipt.message_id
    ]
    assert len(notes) == 1, notes
    (note,) = notes
    assert ask.id in (note.idempotency_key or "")
    assert ":::question" not in note.body
    assert FIX in note.body
    assert f"{slug}/investigation.md" in note.body
    return note.body


def unchanged(
    checkout: Path,
    fake: TakingInbox,
    sessions: dict[str, Session],
    live: dict[str, str] | None = None,
) -> None:
    """A look at the task with its pick in the thread changes no record and sends nothing."""
    before, sends = world.read(checkout, SLUG), len(fake.sends)
    assert looked(checkout, fake, sessions, live=live) == []
    assert (world.read(checkout, SLUG), len(fake.sends)) == (before, sends)


def gone_before_his_pick(tmp_path: Path) -> None:
    """The session ended before his pick. A look before it takes and sends nothing; the look
    after it puts his pick on the record and sends one note, and a later look sends nothing;
    no task starts."""
    checkout, fake, ask = started(tmp_path)
    before = world.read(checkout, SLUG)
    assert looked(checkout, fake, {SLUG: gone()}) == []
    assert (world.read(checkout, SLUG), len(fake.messages)) == (before, 1)
    reply = picked(fake, ask)
    assert looked(checkout, fake, {SLUG: gone()}) == []
    took_his_pick(fake, checkout, reply)
    one_note(fake, ask)
    sends = len(fake.sends)
    assert looked(checkout, fake, {SLUG: gone()}) == []
    assert len(fake.sends) == sends
    assert [one.task.slug for one in tasks.every(checkout / places.STATE)] == [SLUG]


def gone_after_his_pick(tmp_path: Path) -> None:
    """He picked while the session still lived: that look takes and sends nothing, and the
    first look that finds the session gone takes his pick and sends one note."""
    checkout, fake, ask = started(tmp_path)
    reply = picked(fake, ask)
    unchanged(checkout, fake, {SLUG: carrying(live=True)}, {SLUG: LIVE})
    assert looked(checkout, fake, {SLUG: gone()}) == []
    took_his_pick(fake, checkout, reply)
    one_note(fake, ask)


def listed_not_drawn(tmp_path: Path) -> None:
    """The terminal lists the task's session but cannot tell whether its agent runs: it is not
    live and not gone, so the look takes and sends nothing."""
    checkout, fake, ask = started(tmp_path)
    picked(fake, ask)
    unchanged(checkout, fake, {SLUG: carrying(live=False)})


def agent_ended(tmp_path: Path) -> None:
    """The terminal still draws the session's pane, and its agent ended longer than
    `agents.STARTING` ago: Lem no longer counts it as the carrier, so the look takes his pick."""
    checkout, fake, ask = started(tmp_path)
    reply = picked(fake, ask)
    session = from_terminal(opened=MOMENT, agent=False)
    assert looked(checkout, fake, {SLUG: session}) == []
    took_his_pick(fake, checkout, reply)
    one_note(fake, ask)


def agent_starting(tmp_path: Path) -> None:
    """The session opened under `agents.STARTING` seconds ago and no agent runs in it yet: it
    still carries the task, so the look takes and sends nothing."""
    checkout, fake, ask = started(tmp_path)
    picked(fake, ask)
    opened = LATER - timedelta(seconds=agents.STARTING // 2)
    unchanged(checkout, fake, {SLUG: from_terminal(opened=opened, agent=False)})


def agent_unknown(tmp_path: Path) -> None:
    """The terminal draws the session's pane but does not tell whether its agent runs, long
    after `agents.STARTING`: the session is not live, and it still carries the task, so the look
    takes and sends nothing."""
    checkout, fake, ask = started(tmp_path)
    picked(fake, ask)
    unchanged(checkout, fake, {SLUG: from_terminal(opened=MOMENT, agent=None)})


def withdrawn_choice(tmp_path: Path) -> None:
    """Lem withdrew the choice, and he picked in its thread after that: no row, and the look
    takes and sends nothing."""
    checkout, fake, ask = started(tmp_path)
    close.close(checkout, SLUG, (ask.id, "the report changed"), fake)
    picked(fake, ask)
    assert waiting.choice_rows(Look(record=world.read(checkout, SLUG))) == ()
    unchanged(checkout, fake, {SLUG: gone()})


def thread_unread(tmp_path: Path) -> None:
    """The look cannot read the thread: a problem line, the record as it was, and the row
    still there; a later look that reads it takes his pick and sends one note."""
    checkout, fake, ask = started(tmp_path)
    reply = picked(fake, ask)
    before = world.read(checkout, SLUG)
    fake.inbox_runs = False
    assert looked(checkout, fake, {SLUG: gone()}) != []
    assert world.read(checkout, SLUG) == before
    assert waiting.choice_rows(Look(record=before)) != ()
    fake.inbox_runs = True
    assert looked(checkout, fake, {SLUG: gone()}) == []
    took_his_pick(fake, checkout, reply)
    one_note(fake, ask)


def his_note_before_his_pick(tmp_path: Path) -> None:
    """His own words came in the thread before his pick: the note carries them."""
    checkout, fake, ask = started(tmp_path)
    said(fake, ask, NOTE)
    reply = picked(fake, ask)
    assert looked(checkout, fake, {SLUG: gone()}) == []
    took_his_pick(fake, checkout, reply)
    assert NOTE in one_note(fake, ask)


def lost_receipt_of_the_note(tmp_path: Path) -> None:
    """The Inbox took the note and its answer was lost: the next look sends it again, the
    thread holds one note, and his pick is on the record."""
    checkout, fake, ask = started(tmp_path)
    reply = picked(fake, ask)
    fake.lose = 1
    assert looked(checkout, fake, {SLUG: gone()}) != []
    assert looked(checkout, fake, {SLUG: gone()}) == []
    took_his_pick(fake, checkout, reply)
    one_note(fake, ask)


def write_fails_after_the_note(tmp_path: Path) -> None:
    """The write of the record fails after the note went, and his words come after his pick:
    the retry gives the same note, which the Inbox takes, and his pick is on the record."""
    checkout, fake, ask = started(tmp_path)
    reply = picked(fake, ask)
    path = world.folder_of(checkout, SLUG) / tasks.RECORD
    fake.breaks = path
    assert looked(checkout, fake, {SLUG: gone()}) != []
    fake.restored(path)
    said(fake, ask, AFTER)
    assert looked(checkout, fake, {SLUG: gone()}) == []
    took_his_pick(fake, checkout, reply)
    assert AFTER not in one_note(fake, ask)


def live_task_after_two_takes(tmp_path: Path) -> None:
    """Two answered tasks with his picks come before a task whose session lives and has his
    reply, and the read of the second one's thread spends the look's time: the live session is
    still woken in that look, and the first one's pick is taken."""
    terminal = with_caller()
    here = here_of(tmp_path / "shop", terminal)
    checkout = here.where.checkout
    fake = TakingInbox(session=world.SESSION)
    first = answered_choice(checkout, fake)
    second = answered_choice(checkout, fake, SECOND)
    world.inbox_task(checkout, LIVELY)
    path = world.ask_file(checkout.parent / "session" / LIVELY, world.LINE_ASK)
    asked = recorded.Asked(path=path, claude=world.SESSION)
    assert isinstance(put.put(checkout, LIVELY, asked, fake), put.Put)
    session = opening.open_session(here, LIVELY, "new", None, MOMENT).session
    reply = picked(fake, first)
    picked(fake, second)
    said(fake, world.ask_of(checkout, LIVELY), "Yes")
    assert second.receipt is not None
    fake.spend_at = second.receipt.thread_id
    sessions = {SLUG: gone(), SECOND: gone(), LIVELY: carrying(live=True)}
    wake = partial(replies.wake, here, LATER)
    looked(checkout, fake, sessions, wake=wake, live={LIVELY: LIVE})
    assert terminal.told == [(session, f"lem: {LIVELY} inbox")]
    took_his_pick(fake, checkout, reply)


ROWS: tuple[tuple[str, Row], ...] = (
    ("answered-gone-before-pick", gone_before_his_pick),
    ("answered-gone-after-pick", gone_after_his_pick),
    ("answered-listed-not-drawn", listed_not_drawn),
    ("answered-agent-ended", agent_ended),
    ("answered-agent-starting", agent_starting),
    ("answered-agent-unknown", agent_unknown),
    ("answered-withdrawn", withdrawn_choice),
    ("answered-thread-unread", thread_unread),
    ("answered-note-before-pick", his_note_before_his_pick),
    ("answered-lost-receipt", lost_receipt_of_the_note),
    ("answered-write-fails", write_fails_after_the_note),
    ("answered-live-task-after-takes", live_task_after_two_takes),
)
