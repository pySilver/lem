"""The rows of the table test `inbox` for an answered task whose session is gone: the board's
server takes the owner's pick of the task's choice from his Inbox, puts it on the task's record,
and sends one note in the task's thread that asks nothing; it takes nothing while a session still
carries the task, and nothing while it cannot read the thread.

Each row runs looks of the server at the tasks' asks as the look of the Inbox runs them
(`again_wakes.stepped`) with the fake Inbox as the look's port and disposable records. Each look
takes every task's session from the fake terminal as the look at the workspace does
(`looking.looked_with`, which calls `session_of`): a task no session carries has no entry
there. The fake Inbox here can also lose
the receipt of its next send, make the next write of a record fail after its next send, and
spend the look's time at its read of one thread. The server's own call of the Inbox fails a row
that reaches it.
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
from lem.addons.inbox import again_wakes, client, replies
from lem.addons.inbox import records as server_records
from lem.addons.inbox.delivery import Delivery
from lem.addons.inbox.messages import Door
from lem.app.asks import put, recorded
from lem.app.decisions.writing import updated
from lem.app.owner import looking, merge_bases
from lem.app.sessions import agents, log, opening
from lem.app.sessions.acts import HERE, Open
from lem.kernel.errors import Refusal
from lem.model.owner import waiting
from lem.model.owner.looks import Look
from lem.ports.plannotator_threads import ThreadAnswer
from lem.store import places, survey, tasks
from unit.asks import world
from unit.sessions.terminal import AGENT, with_caller
from unit.sessions.world import here_of

if TYPE_CHECKING:
    from collections.abc import Callable, Generator
    from datetime import datetime
    from pathlib import Path

    from lem.app.sessions.here import Here
    from lem.ports.plannotator_inbox import Message
    from lem.ports.plannotator_inbox import Sent as InboxSent
    from lem.ports.plannotator_threads import Thread
    from lem.ports.terminal import Foreground
    from lem.records.asks import Ask
    from lem.records.record import Record
    from unit.sessions.terminal import LookingTerminal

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
# The owner's own session in another window that a here open of the task names, and the stable
# token of its right pane, where the task's agent runs.
HERE_SESSION = "S-HIS"
SHAPE_PANE = "P-SHAPE"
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
    kept: bytes | None = None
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
        """The record `path` as it was before the send that broke it, when a send broke it."""
        if self.kept is not None:
            path.write_bytes(self.kept)


@dataclass(frozen=True, slots=True, kw_only=True)
class Answered:
    """The answered task `SLUG` of a row: its workspace, the terminal of its sessions, its
    Inbox, and its choice as the record holds it."""

    here: Here
    terminal: LookingTerminal
    fake: TakingInbox
    ask: Ask

    @property
    def checkout(self) -> Path:
        """The workspace's main checkout."""
        return self.here.where.checkout

    @property
    def session(self) -> str:
        """The id of the session that Lem opened for the task."""
        opened = log.carrier(log.read(self.here.folder(SLUG)))
        assert opened is not None
        return opened.session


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
    here: Here,
    port: TakingInbox,
    *,
    at: datetime = LATER,
    wake: Callable[[str], bool] = woke_none,
    live: dict[str, str] | None = None,
) -> list[str]:
    """One look of the server at `at` at every task of the workspace of `here`, each with its
    session as the look at the terminal gives it, and no merge base, which no take reads: the
    look's problem lines."""
    state = here.where.state
    seen = looking.looked_with(here, at, survey.records(state), merge_bases.Bases())
    assert seen.unknown is None, seen.unknown
    with server(here.where.checkout) as service:
        delivery = Delivery(
            state=state,
            now=at,
            service=service,
            wake=wake,
            prepare=no_prepare,
            saved=server_records.Record(),
        )
        port.delivery = delivery
        again_wakes.stepped(delivery, port=port, looks=seen.looks, live=live or {})
    return delivery.problems


def ended(record: Record) -> Record:
    """The task moved to answered, as `lem task move SLUG answered` leaves it."""
    return replace(record, task=replace(record.task, status="answered", hold=None))


def answered_choice(
    checkout: Path,
    fake: TakingInbox,
    slug: str = SLUG,
    *,
    carried: tuple[Here, datetime] | None = None,
) -> Ask:
    """The task `slug` investigated, its report beside it, its choice put in its Inbox thread by
    the session `world.SESSION`, its session opened in the terminal of `carried` at its moment
    when given, and the task answered: the ask as the record holds it."""
    world.inbox_task(checkout, slug)
    report = world.folder_of(checkout, slug) / "investigation.md"
    report.write_text("# Why the export is slow\n", encoding="utf-8")
    path = world.ask_file(checkout.parent / "session" / slug, CHOICE)
    named = world.explainer(checkout, slug)
    asked = recorded.Asked(path=path, claude=world.SESSION, explainer=named)
    assert isinstance(put.put(checkout, slug, asked, fake), put.Put)
    if carried is not None:
        here, at = carried
        opening.open_session(here, slug, "new", None, at)
    updated(checkout / places.STATE, slug, ended)
    return world.ask_of(checkout, slug)


def started(tmp_path: Path, opened: datetime | None = None) -> Answered:
    """The answered task of `SLUG` in a fresh workspace, with the session Lem opened for it at
    `opened`, or with no session that carries it."""
    terminal = with_caller()
    here = here_of(tmp_path / "shop", terminal)
    fake = TakingInbox(session=world.SESSION)
    carried = None if opened is None else (here, opened)
    ask = answered_choice(here.where.checkout, fake, carried=carried)
    return Answered(here=here, terminal=terminal, fake=fake, ask=ask)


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
    asks nothing, and carries his pick as its answer, that the session ended, and `/lem new`
    with the path of the task's report. Its body."""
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
    assert f": {FIX}." in note.body
    assert f"The session of {slug} ended" in note.body
    report = f".lem/state/tasks/{slug}/investigation.md"
    assert f"`/lem new` at your Mac with `{report}`" in note.body
    return note.body


def unchanged(task: Answered, live: dict[str, str] | None = None) -> None:
    """A look at the task with its pick in the thread changes no record and sends nothing."""
    before, sends = world.read(task.checkout, SLUG), len(task.fake.sends)
    assert looked(task.here, task.fake, live=live) == []
    assert (world.read(task.checkout, SLUG), len(task.fake.sends)) == (before, sends)


def gone_before_his_pick(tmp_path: Path) -> None:
    """No session carries the task when he picks, so the terminal has no entry for it. A look
    before his pick takes and sends nothing; the look after it puts his pick on the record and
    sends one note, and a later look sends nothing; no task starts."""
    task = started(tmp_path)
    checkout, fake, ask = task.checkout, task.fake, task.ask
    before = world.read(checkout, SLUG)
    assert looked(task.here, fake) == []
    assert (world.read(checkout, SLUG), len(fake.messages)) == (before, 1)
    reply = picked(fake, ask)
    assert looked(task.here, fake) == []
    took_his_pick(fake, checkout, reply)
    one_note(fake, ask)
    sends = len(fake.sends)
    assert looked(task.here, fake) == []
    assert len(fake.sends) == sends
    assert [one.task.slug for one in tasks.every(checkout / places.STATE)] == [SLUG]


def gone_after_his_pick(tmp_path: Path) -> None:
    """He picked while the agent of the task's session still ran: that look takes and sends
    nothing. Then the terminal closes the session's pane, and the next look takes his pick and
    sends one note."""
    task = started(tmp_path, MOMENT)
    reply = picked(task.fake, task.ask)
    unchanged(task, {SLUG: LIVE})
    task.terminal.close(task.session, when_unselected=False)
    assert looked(task.here, task.fake) == []
    took_his_pick(task.fake, task.checkout, reply)
    one_note(task.fake, task.ask)


def listed_not_drawn(tmp_path: Path) -> None:
    """The terminal lists the session's pane long after its open but does not draw it, so it
    cannot tell whether its agent runs: the session still carries the task, and the look takes
    and sends nothing. Once the pane closes, the next look takes his pick."""
    task = started(tmp_path, MOMENT)
    reply = picked(task.fake, task.ask)
    task.terminal.grounds[task.session] = None
    unchanged(task)
    task.terminal.close(task.session, when_unselected=False)
    assert looked(task.here, task.fake) == []
    took_his_pick(task.fake, task.checkout, reply)


def agent_ended(tmp_path: Path) -> None:
    """The terminal still draws the session's pane, and its agent ended longer than
    `agents.STARTING` ago: Lem no longer counts it as the carrier, so the look takes his pick."""
    task = started(tmp_path, MOMENT)
    reply = picked(task.fake, task.ask)
    task.terminal.end_agent(task.session)
    assert looked(task.here, task.fake) == []
    took_his_pick(task.fake, task.checkout, reply)
    one_note(task.fake, task.ask)


def agent_starting(tmp_path: Path) -> None:
    """The session opened under `agents.STARTING` seconds ago and no agent runs in it: it still
    carries the task, so the look takes and sends nothing. A look once `agents.STARTING` passed
    with still no agent takes his pick."""
    task = started(tmp_path, LATER - timedelta(seconds=agents.STARTING // 2))
    reply = picked(task.fake, task.ask)
    task.terminal.end_agent(task.session)
    unchanged(task)
    after = LATER + timedelta(seconds=agents.STARTING)
    assert looked(task.here, task.fake, at=after) == []
    took_his_pick(task.fake, task.checkout, reply)


def in_another_window(tmp_path: Path) -> None:
    """The session's pane moved to another window of the Mac, where its agent still runs: it
    still carries the task, so the look takes and sends nothing. Once that window closes the
    pane too, the next look takes his pick."""
    task = started(tmp_path, MOMENT)
    reply = picked(task.fake, task.ask)
    del task.terminal.panes[task.session]
    task.terminal.elsewhere[task.session] = AGENT
    unchanged(task)
    del task.terminal.elsewhere[task.session]
    assert looked(task.here, task.fake) == []
    took_his_pick(task.fake, task.checkout, reply)


def shaped_elsewhere(task: Answered, left: Foreground, right: Foreground) -> str:
    """The owner's own session `HERE_SESSION`, in another window of the Mac, carries the task
    by a here open of its right pane, whose stable token is `SHAPE_PANE`, with `left` and
    `right` in its panes: the session's id."""
    opened = Open(
        at=MOMENT,
        session=HERE_SESSION,
        name="main",
        phase="investigate",
        why=HERE,
        pane="right",
        pane_id=SHAPE_PANE,
    )
    log.append(task.here.folder(SLUG), opened)
    task.terminal.elsewhere[HERE_SESSION] = left
    task.terminal.splits[HERE_SESSION] = right
    task.terminal.slots[SHAPE_PANE] = "right"
    return HERE_SESSION


def right_pane_in_another_window(tmp_path: Path) -> None:
    """The task's agent runs in the right pane of the owner's session in another window, and
    his main pane holds a shell: the session still carries the task, so the look takes and
    sends nothing. Once that window closes the session, the next look takes his pick."""
    task = started(tmp_path)
    session = shaped_elsewhere(task, (), AGENT)
    reply = picked(task.fake, task.ask)
    unchanged(task)
    del task.terminal.elsewhere[session]
    assert looked(task.here, task.fake) == []
    took_his_pick(task.fake, task.checkout, reply)


def right_pane_ended_in_another_window(tmp_path: Path) -> None:
    """The task's agent ended in the right pane of the owner's session in another window, and
    his own agent runs in its main pane: Lem no longer counts that session as the carrier, so
    the look takes his pick."""
    task = started(tmp_path)
    shaped_elsewhere(task, AGENT, ())
    reply = picked(task.fake, task.ask)
    assert looked(task.here, task.fake) == []
    took_his_pick(task.fake, task.checkout, reply)


def token_lost_in_another_window(tmp_path: Path) -> None:
    """The owner's session in another window is listed, and none of its panes holds the token
    of the here open that carries the task: the read cannot place the agent, so the session is
    neither live nor gone, and the look takes and sends nothing. Once that window closes the
    session, the next look takes his pick."""
    task = started(tmp_path)
    session = shaped_elsewhere(task, (), AGENT)
    del task.terminal.slots[SHAPE_PANE]
    reply = picked(task.fake, task.ask)
    unchanged(task)
    del task.terminal.elsewhere[session]
    assert looked(task.here, task.fake) == []
    took_his_pick(task.fake, task.checkout, reply)


def thread_unread(tmp_path: Path) -> None:
    """The look cannot read the thread: a problem line, the record as it was, and the row
    still there; a later look that reads it takes his pick and sends one note."""
    task = started(tmp_path)
    checkout, fake = task.checkout, task.fake
    reply = picked(fake, task.ask)
    before = world.read(checkout, SLUG)
    fake.inbox_runs = False
    assert looked(task.here, fake) != []
    assert world.read(checkout, SLUG) == before
    assert waiting.choice_rows(Look(record=before)) != ()
    fake.inbox_runs = True
    assert looked(task.here, fake) == []
    took_his_pick(fake, checkout, reply)
    one_note(fake, task.ask)


def his_note_before_his_pick(tmp_path: Path) -> None:
    """His own words came in the thread before his pick: the one note carries them."""
    task = started(tmp_path)
    said(task.fake, task.ask, NOTE)
    reply = picked(task.fake, task.ask)
    assert looked(task.here, task.fake) == []
    assert NOTE in one_note(task.fake, task.ask)
    took_his_pick(task.fake, task.checkout, reply)


def lost_receipt_of_the_note(tmp_path: Path) -> None:
    """The Inbox took the note and its answer was lost: the next look sends it again, the
    thread holds one note, and his pick is on the record."""
    task = started(tmp_path)
    reply = picked(task.fake, task.ask)
    task.fake.lose = 1
    first = looked(task.here, task.fake)
    second = looked(task.here, task.fake)
    one_note(task.fake, task.ask)
    assert (first != [], second) == (True, [])
    took_his_pick(task.fake, task.checkout, reply)


def write_fails_after_the_note(tmp_path: Path) -> None:
    """The write of the record fails after the note went, and his words come after his pick:
    the retry gives the same note, which the Inbox takes, and his pick is on the record."""
    task = started(tmp_path)
    fake = task.fake
    reply = picked(fake, task.ask)
    path = world.folder_of(task.checkout, SLUG) / tasks.RECORD
    fake.breaks = path
    first = looked(task.here, fake)
    fake.restored(path)
    said(fake, task.ask, AFTER)
    second = looked(task.here, fake)
    assert AFTER not in one_note(fake, task.ask)
    assert (first != [], second) == (True, [])
    took_his_pick(fake, task.checkout, reply)


def live_task_after_two_takes(tmp_path: Path) -> None:
    """Two answered tasks that no session carries, with his picks, come before a task whose
    session lives and has his reply, and the read of the second one's thread spends the look's
    time: the live session is still woken in that look, and the first one's pick is taken."""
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
    wake = partial(replies.wake, here, LATER)
    looked(here, fake, wake=wake, live={LIVELY: LIVE})
    assert terminal.told == [(session, f"lem: {LIVELY} inbox")]
    took_his_pick(fake, checkout, reply)


ROWS: tuple[tuple[str, Row], ...] = (
    ("answered-gone-before-pick", gone_before_his_pick),
    ("answered-gone-after-pick", gone_after_his_pick),
    ("answered-listed-not-drawn", listed_not_drawn),
    ("answered-agent-ended", agent_ended),
    ("answered-agent-starting", agent_starting),
    ("answered-in-another-window", in_another_window),
    ("answered-right-pane-in-another-window", right_pane_in_another_window),
    ("answered-right-pane-ended-in-another-window", right_pane_ended_in_another_window),
    ("answered-token-lost-in-another-window", token_lost_in_another_window),
    ("answered-thread-unread", thread_unread),
    ("answered-note-before-pick", his_note_before_his_pick),
    ("answered-lost-receipt", lost_receipt_of_the_note),
    ("answered-write-fails", write_fails_after_the_note),
    ("answered-live-task-after-takes", live_task_after_two_takes),
)
