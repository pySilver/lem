"""The table test `inbox` of the merged list: the owner's reply, the wakes it makes, and a send
whose receipt is lost, the rows C173, C174 and C175 of the area "11 Questions and sessions"
(`docs/plans/2026-12-10-suite-questions-and-sessions.md`, task 2).

A question reaches his Inbox by two paths, the task's ask (`app/asks/send.py`) and the server's
own entries (`addons/inbox/delivery.py`), so C173 and C174 have a row on each (decision 4 of the
plan): a row on one path alone leaves the other free to send twice or to wake twice. The fake
Plannotator counts each call of its `send` (`FakePlannotator.sends`), and the server's Inbox is
`httpx.MockTransport` behind `tests/fakes/inbox.py`, whose handler here counts its calls. The
wakes reach the fake terminal of a task's session (`unit.sessions.terminal`), which keeps each
line told and each session opened. The rows `answered-*` are the server's take of an answered
task's choice when its session is gone (`unit/asks/answered_take.py`).
"""

import json
import math
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import timedelta
from functools import partial
from typing import TYPE_CHECKING

import httpx
import pytest

from fakes import inbox as inbox_wire
from fakes import sessions as on_record
from fakes.plannotator import FakePlannotator
from fakes.records import MOMENT
from lem.addons.inbox import asks as server_asks
from lem.addons.inbox import client, replies, rules, store
from lem.addons.inbox.delivery import Delivery
from lem.addons.inbox.live import live_of, session_of
from lem.addons.inbox.messages import Door, Payload, Sent
from lem.addons.inbox.records import Entry, Record, Wait
from lem.addons.inbox.records import Look as InboxLook
from lem.app.asks import put, recorded, show
from lem.app.owner import looking, merge_bases
from lem.app.sessions import opening, waking
from lem.kernel.errors import Refusal
from lem.model.owner.looks import Look, Session
from lem.ports.plannotator_inbox import Message as InboxMessage
from lem.ports.plannotator_threads import ThreadAnswer
from lem.records.sessions import SessionLine
from lem.store import guard, survey, tasks
from unit.asks import answered_take, world
from unit.sessions.terminal import LookingTerminal, with_caller
from unit.sessions.world import here_of, made

if TYPE_CHECKING:
    from collections.abc import Callable, Generator
    from datetime import datetime
    from pathlib import Path

    from lem.app.sessions.here import Here
    from lem.ports.plannotator_inbox import Message
    from lem.ports.plannotator_inbox import Sent as InboxSent

EXPORT = world.SLUG
OTHER = "gift-note"
LATER = MOMENT + timedelta(minutes=5)
# The look's moment, by which a wake sent at MOMENT that no turn followed is unanswered
# (`unheard.UNANSWERED_AFTER`).
UNHEARD = MOMENT + timedelta(minutes=15)
OPEN = Door(running=True, url="http://127.0.0.1:19080")
# The Claude Code ids of the session that asked the server's question, of the task's newest
# live session, and of the other task's session.
ASKED = "c-asked"
LIVE = "c-live"
ELSEWHERE = "c-other"
# The Claude Code session that a clear of the task's live session starts in its pane.
CLEARED = "c-cleared"
# A live session of each task, as the Inbox's look gives it.
LIVING = Session(live=True, since=MOMENT)
# His pick of Start again on a start again's question, and the words of his reply that sends it.
PICK = "Start again"
PICKED = ThreadAnswer(selected=(PICK,))

type Handler = Callable[[httpx.Request], httpx.Response]
type Row = Callable[[Path], None]


def answered(result: dict[str, object]) -> httpx.Response:
    """The Inbox's JSON-RPC answer with the tool's structured `result`."""
    reply = {"jsonrpc": "2.0", "id": 1, "result": {"structuredContent": result}}
    return httpx.Response(200, json=reply)


@contextmanager
def server_inbox(where: Path, handler: Handler) -> Generator[client.Inbox]:
    """The server's call of the owner's Inbox, each call of it to `handler`."""
    transport = httpx.MockTransport(inbox_wire.answering(handler))
    with httpx.Client(transport=transport) as http:
        yield client.Inbox(opened=OPEN, cwd=where, http=http, until=math.inf)


def no_prepare(wait: Wait) -> Entry:
    """A look that has no new wait prepares no message."""
    pytest.fail(f"the look prepared a message for {wait.key}")


def line_put(checkout: Path, slug: str, inbox: FakePlannotator) -> None:
    """`lem ask put SLUG` of the session `world.SESSION` with one line's question, which goes
    to the task's Inbox thread."""
    path = world.ask_file(checkout.parent / "session" / slug, world.LINE_ASK)
    asked = recorded.Asked(path=path, claude=world.SESSION)
    assert isinstance(put.put(checkout, slug, asked, inbox), put.Put)


@dataclass
class LosingPlannotator(FakePlannotator):
    """The fake Inbox, whose first `send` posts the message and then loses its receipt."""

    lost: int = 1

    def send(self, message: Message) -> InboxSent:
        sent = super().send(message)
        if len(self.sends) <= self.lost:
            raise Refusal(
                "plannotator-inbox-call",
                "plannotator inbox call send_message gave no receipt",
                "read Plannotator's words",
            )
        return sent


def lost_receipt_of_an_ask(tmp_path: Path) -> None:
    """C173, the task's ask: the Inbox took the message and its receipt was lost. The ask stays
    on record with its stored text and its key and no receipt; the next `lem ask show` sends it
    again with the same key and the same payload, the Inbox holds one message, and the ask has
    that message's receipt."""
    checkout = world.workspace(tmp_path / "shop")
    world.inbox_task(checkout)
    fake = LosingPlannotator(session=world.SESSION)
    path = world.ask_file(tmp_path / "session", world.LINE_ASK)
    with pytest.raises(Refusal):
        put.put(checkout, EXPORT, recorded.Asked(path=path, claude=world.SESSION), fake)
    ask = world.ask_of(checkout)
    assert ask.receipt is None
    assert ask.idempotency_key == f"lem-{EXPORT}-{ask.id}"
    assert (world.folder_of(checkout) / ask.path).is_file()
    world.show_asks(checkout, fake)
    assert len(fake.sends) == 2
    assert fake.sends[0] == fake.sends[1]
    assert fake.sends[1].idempotency_key == ask.idempotency_key
    assert len(fake.messages) == 1
    receipt = world.ask_of(checkout).receipt
    assert receipt is not None
    assert receipt.message_id == fake.messages[0][0].message_id


def lost_receipt_of_an_entry(tmp_path: Path) -> None:
    """C173, the server's own entry: its first send gets no answer. The entry keeps its payload
    and its key, and the next run of the delivery retries it with one more call of the same key
    and payload, prepares no second message, and keeps the receipt."""
    state = tmp_path / "state"
    guard.writable(state)
    calls: list[dict[str, object]] = []
    prepared: list[str] = []
    wait = Wait(
        key=f"breaker:{EXPORT}",
        task=EXPORT,
        kind="breaker",
        since=MOMENT,
        asks=True,
        session=ASKED,
    )
    payload = Payload(
        body="Help, park or drop?",
        idempotency_key=f"lem-{EXPORT}-breaker",
        thread=EXPORT,
    )

    def prepare(given: Wait) -> Entry:
        prepared.append(given.key)
        return Entry(wait=given, key=payload.idempotency_key, payload=payload)

    def request(sent: httpx.Request) -> httpx.Response:
        call = json.loads(sent.content)["params"]
        assert call["name"] == "send_message"
        calls.append(call["arguments"])
        if len(calls) == 1:
            message = "the Inbox took the message, and its answer was lost"
            raise httpx.ReadTimeout(message)
        return answered({"message_id": "msg_1", "url": "/thread/1"})

    look = InboxLook(now=MOMENT + rules.HOLD, door=OPEN, waits=(wait,))
    with server_inbox(tmp_path, request) as service:
        delivery = partial(
            Delivery,
            state=state,
            now=look.now,
            service=service,
            wake=lambda task: pytest.fail(f"the send woke {task}"),
            prepare=prepare,
        )
        failed = delivery(saved=Record()).run(look, {})
        assert failed.problem is not None
        kept = store.read(state).entries
        assert [(one.key, one.payload, one.sent) for one in kept] == [
            (payload.idempotency_key, payload, None)
        ]
        done = delivery(saved=store.read(state)).run(look, {})
    assert len(calls) == 2
    assert calls[0] == calls[1]
    assert calls[1]["idempotency_key"] == payload.idempotency_key
    assert prepared == [wait.key]
    assert [(one.payload, one.sent) for one in done.entries] == [
        (None, Sent(message_id="msg_1", url="/thread/1"))
    ]
    assert done.problem is None


def server_look(here: Here, inbox: FakePlannotator, live: dict[str, str]) -> None:
    """One look of the server at the tasks' asks: each task read again, and its session live;
    the wake is the server's (`replies.wake`), `lem: SLUG inbox`."""
    state = here.where.state

    def nowhere(sent: httpx.Request) -> httpx.Response:
        pytest.fail(f"the look called the server's Inbox: {sent.content!r}")

    looks = tuple(
        Look(record=tasks.read(state, slug), session=LIVING) for slug in (EXPORT, OTHER)
    )
    with server_inbox(here.where.checkout, nowhere) as service:
        delivery = Delivery(
            state=state,
            now=LATER,
            service=service,
            wake=partial(replies.wake, here, LATER),
            prepare=no_prepare,
            saved=Record(),
        )
        server_asks.acted(delivery, port=inbox, looks=looks, live=live)
    assert delivery.problems == []


def reply_wakes_the_asks_task(tmp_path: Path) -> None:
    """C174, the task's ask: two tasks, each with an Inbox question a session that is gone
    sent; the first has two live sessions and the owner's reply in its thread. Two looks of the
    server tell one line, `lem: SLUG inbox`, to that task's newest session."""
    terminal = with_caller()
    here = here_of(tmp_path / "shop", terminal)
    checkout = here.where.checkout
    fake = FakePlannotator(session=world.SESSION)
    for slug in (EXPORT, OTHER):
        world.inbox_task(checkout, slug)
        line_put(checkout, slug, fake)
    first = opening.open_session(here, EXPORT, "new", None, MOMENT).session
    opening.open_session(here, OTHER, "new", None, MOMENT)
    newest = opening.open_session(here, EXPORT, "owner", first, LATER).session
    receipt = world.ask_of(checkout, EXPORT).receipt
    assert receipt is not None
    fake.owner_reply(receipt.thread_id, "B")
    live = {EXPORT: LIVE, OTHER: ELSEWHERE}
    server_look(here, fake, live)
    server_look(here, fake, live)
    assert terminal.told == [(newest, f"lem: {EXPORT} inbox")]


def opened_with_claude(here: Here, slug: str, claude: str, replacing: str) -> str:
    """A new session of the task beside `replacing`, at LATER, and the hook's record of its
    Claude Code id `claude`: the session's id."""
    made_now = opening.open_session(here, slug, "owner", replacing, LATER)
    started(here, slug, claude, made_now.session, LATER)
    return made_now.session


def started(here: Here, slug: str, claude: str, pane: str, at: datetime) -> None:
    """The `session-start` hook's record of the Claude Code session `claude` in `pane`."""
    line = SessionLine(
        at=at, source="startup", claude=claude, transcript="t", pane=pane, task=slug
    )
    on_record.append(here.folder(slug), line)


def reply_to_an_entry(
    tmp_path: Path, newest_claude: str
) -> tuple[list[str], list[tuple[str, str]], str]:
    """C174, the server's own entry: two tasks, each with a live session, and a sent question
    of the first that went as the Claude Code session `ASKED`; its newest live session's hook
    record names `newest_claude`, and the thread holds one reply of the owner after the
    question. Two runs of the delivery: the threads it read, the lines told, and the newest
    session."""
    terminal = with_caller()
    here = here_of(tmp_path / "shop", terminal)
    for slug in (EXPORT, OTHER):
        made(here, slug, status="building", lead="builder")
    first = opening.open_session(here, EXPORT, "new", None, MOMENT).session
    started(here, EXPORT, ASKED, first, MOMENT)
    other = opening.open_session(here, OTHER, "new", None, MOMENT).session
    started(here, OTHER, ELSEWHERE, other, MOMENT)
    newest = opened_with_claude(here, EXPORT, newest_claude, first)
    state = here.where.state
    looks = [
        Look(record=tasks.read(state, slug), session=LIVING) for slug in (EXPORT, OTHER)
    ]
    live = {
        look.record.task.slug: found
        for look in looks
        if (found := session_of(here, look)) is not None
    }
    assert live == {EXPORT: newest_claude, OTHER: ELSEWHERE}
    wait = Wait(
        key=f"breaker:{EXPORT}",
        task=EXPORT,
        kind="breaker",
        since=MOMENT,
        asks=True,
        session=ASKED,
    )
    entry = Entry(wait=wait, key="k", sent=Sent(message_id="msg_1", url="/thread/1"))
    reads: list[str] = []

    def request(sent: httpx.Request) -> httpx.Response:
        call = json.loads(sent.content)["params"]
        assert call["name"] == "read_thread"
        reads.append(call["arguments"]["message_id"])
        messages = [
            {"id": "msg_1", "author": {"kind": "agent"}},
            {"id": "reply", "author": {"kind": "person"}},
        ]
        return answered({"thread": {"messages": messages}})

    look = InboxLook(now=LATER, door=OPEN, waits=(wait,))
    with server_inbox(here.where.checkout, request) as service:
        saved = Record(entries=(entry,))
        for _ in range(2):
            delivery = Delivery(
                state=state,
                now=LATER,
                service=service,
                wake=partial(replies.wake, here, LATER),
                prepare=no_prepare,
                saved=saved,
            )
            saved = delivery.run(look, live)
            assert saved.problem is None
    return reads, terminal.told, newest


def reply_wakes_the_entrys_task(tmp_path: Path) -> None:
    """C174, the server's own entry: the newest session is another Claude Code session than the
    one the question went as, so the reply wakes it, once in two runs."""
    reads, told, newest = reply_to_an_entry(tmp_path, LIVE)
    assert told == [(newest, f"lem: {EXPORT} inbox")]
    assert set(reads) == {"msg_1"}


def reply_to_the_asking_session_wakes_nothing(tmp_path: Path) -> None:
    """C174, the server's own entry: the newest session is the Claude Code session the question
    went as (its hook record names `ASKED`), which Plannotator brings the reply to; no thread is
    read and nothing is told."""
    reads, told, _ = reply_to_an_entry(tmp_path, ASKED)
    assert (reads, told) == ([], [])


def one_reply(sent: httpx.Request) -> httpx.Response:
    """The thread of the question `msg_1`: the question, and one reply of the owner's."""
    call = json.loads(sent.content)["params"]
    assert call["name"] == "read_thread"
    messages = [
        {"id": "msg_1", "author": {"kind": "agent"}},
        {"id": "reply", "author": {"kind": "person"}},
    ]
    return answered({"thread": {"messages": messages}})


def woke(into: list[str], current: str, task: str) -> bool:
    """The server's wake of the task `task`, which reaches its live session `current`."""
    into.append(f"{task} {current}")
    return True


def clear_and_resume_wakes_each_session_once(tmp_path: Path) -> None:
    """C174, the server's own entry: one reply to a question of a session that is gone. The
    look wakes the live session `LIVE`; a clear makes `CLEARED` live, which is woken once; a
    resume back to `LIVE` before either acted wakes nobody again: a session is never woken
    twice for one reply."""
    state = tmp_path / "state"
    guard.writable(state)
    wait = Wait(
        key=f"breaker:{EXPORT}",
        task=EXPORT,
        kind="breaker",
        since=MOMENT,
        asks=True,
        session=ASKED,
    )
    entry = Entry(wait=wait, key="k", sent=Sent(message_id="msg_1", url="/thread/1"))
    look = InboxLook(now=LATER, door=OPEN, waits=(wait,))
    saved = Record(entries=(entry,))
    woken: list[str] = []
    with server_inbox(tmp_path, one_reply) as service:
        for current in (LIVE, CLEARED, LIVE):
            delivery = Delivery(
                state=state,
                now=LATER,
                service=service,
                wake=partial(woke, woken, current),
                prepare=no_prepare,
                saved=saved,
            )
            saved = delivery.run(look, {EXPORT: current})
            assert saved.problem is None
    assert woken == [f"{EXPORT} {LIVE}", f"{EXPORT} {CLEARED}"]


def unanswered_session_gets_no_second_wake(tmp_path: Path) -> None:
    """C174, the task's ask: the task's live session has not answered Lem's last wake, whose
    line still waits in its mailbox, when the owner replies in the Inbox. Two looks of the
    server, each with the live sessions as the board's look gives them, tell it no more line."""
    terminal = with_caller()
    here = here_of(tmp_path / "shop", terminal)
    checkout = here.where.checkout
    fake = answered_take.TakingInbox(session=world.SESSION)
    world.inbox_task(checkout, EXPORT)
    line_put(checkout, EXPORT, fake)
    session = opening.open_session(here, EXPORT, "new", None, MOMENT).session
    started(here, EXPORT, LIVE, session, MOMENT)
    assert waking.wake(here, EXPORT, "owner", None, MOMENT).woke
    receipt = world.ask_of(checkout, EXPORT).receipt
    assert receipt is not None
    fake.owner_reply(receipt.thread_id, "B")
    wake = partial(replies.wake, here, UNHEARD)
    for _ in range(2):
        shown = looking.looked_with(
            here, UNHEARD, survey.records(here.where.state), merge_bases.Bases()
        )
        (found,) = shown.looks
        assert found.session is not None
        assert found.session.live
        live = live_of(here, shown)
        answered_take.looked(here, fake, at=UNHEARD, wake=wake, live=live)
    assert terminal.told == [(session, f"lem: {EXPORT} owner")]


def again_task(tmp_path: Path) -> tuple[Here, FakePlannotator]:
    """A building task with no start again yet: its workspace and the fake Inbox."""
    here = here_of(tmp_path / "shop", with_caller())
    made(here, EXPORT, status="building", lead="builder")
    return here, FakePlannotator(session=world.SESSION)


def again_asked(here: Here, fake: FakePlannotator, ask: dict[str, object]) -> None:
    """`again.json` of the task with one more ask, `ask` as its JSON, which the code before
    the change reads too, its moment the fake Inbox's clock unless `ask` names one."""
    path = here.folder(EXPORT) / "again.json"
    found = json.loads(path.read_text()) if path.is_file() else {"asks": []}
    at = fake.clock.strftime("%Y-%m-%dT%H:%M:%SZ")
    found["asks"].append({"at": at, **ask})
    path.write_text(json.dumps(found), encoding="utf-8")


def again_question(
    here: Here, fake: FakePlannotator, to: str | None
) -> tuple[str, str]:
    """Lem's question of the task's start again, sent in its Inbox thread as the session `to`
    (None: as nobody) and written as an ask of `again.json`: the thread and the question's
    block, `MESSAGE/KEY`."""
    body = f":::question\nStart {EXPORT} again?\n\n- [ ] Start again\n:::\n"
    name = f"again-{len(fake.messages)}"
    sent = fake.send(InboxMessage(thread=EXPORT, body=body, idempotency_key=name))
    key = sent.questions[0].key
    ask = {"thread_id": sent.thread_id, "message_id": sent.message_id, "key": key}
    again_asked(here, fake, {**ask, "to": to})
    return sent.thread_id, f"{sent.message_id}/{key}"


def again_picked(
    tmp_path: Path, to: str | None, answer: ThreadAnswer = PICKED, said: str = PICK
) -> tuple[Here, FakePlannotator, str]:
    """A building task whose start again was asked in its Inbox thread as the session `to`
    (None: as nobody), with no intent, and the owner's reply `said` that sends `answer` on it,
    his pick of Start again unless named: its workspace, the fake Inbox and the reply's id."""
    here, fake = again_task(tmp_path)
    thread, block = again_question(here, fake, to)
    reply = fake.owner_answers(thread, {block: answer}, said)
    return here, fake, reply


def again_looks(
    here: Here,
    fake: FakePlannotator,
    sessions: tuple[str, ...],
    since: datetime = MOMENT,
) -> list[str]:
    """One look of the server at LATER for each live session of `sessions` in turn, each
    opened at `since`, the server's own record kept from one look to the next: each wake, as
    `SLUG SESSION`."""
    from lem.addons.inbox import again_wakes

    state = here.where.state
    woken: list[str] = []
    for current in sessions:
        session = Session(live=True, since=since)
        looks = (Look(record=tasks.read(state, EXPORT), session=session),)
        live = {EXPORT: current}
        with server_inbox(here.where.checkout, no_read) as service:
            delivery = Delivery(
                state=state,
                now=LATER,
                service=service,
                wake=partial(woke, woken, current),
                prepare=no_prepare,
                saved=store.read(state),
                asks=partial(again_wakes.stepped, port=fake, looks=looks, live=live),
            )
            look = InboxLook(now=LATER, door=OPEN, waits=())
            assert delivery.run(look, live).problem is None
    return woken


def no_read(sent: httpx.Request) -> httpx.Response:
    """The server's Inbox, which a look with no entry never calls."""
    pytest.fail(f"the look called the server's Inbox: {sent.content!r}")


def again_pick_wakes_each_session_once(tmp_path: Path) -> None:
    """Criterion 4: his pick of Start again on a question that went as nobody wakes the task's
    live session once in two looks; a clear makes `CLEARED` live, which is woken once; a
    resume back to `LIVE` wakes nobody again."""
    here, fake, _ = again_picked(tmp_path, None)
    woken = again_looks(here, fake, (LIVE, LIVE, CLEARED, LIVE))
    assert woken == [f"{EXPORT} {LIVE}", f"{EXPORT} {CLEARED}"]


def again_pick_to_the_live_session_wakes_only_the_next(tmp_path: Path) -> None:
    """Criterion 4: the question went as the task's session `LIVE`, which Plannotator brings
    his pick to, so the look wakes it not; the next session, `CLEARED`, is woken once."""
    here, fake, _ = again_picked(tmp_path, LIVE)
    woken = again_looks(here, fake, (LIVE, CLEARED, CLEARED))
    assert woken == [f"{EXPORT} {CLEARED}"]


def again_pick_listed_at_start_wakes_nobody(tmp_path: Path) -> None:
    """Criterion 4: a session that opens after his pick hears it once, at its start: its `lem
    ask show` lists the pick with the line that runs it, and no reply for `lem ask took`; the
    look then wakes it not."""
    here, fake, reply = again_picked(tmp_path, None)
    shown = show.show(here.where.checkout, EXPORT, fake, LIVE)
    assert shown.replies == ()
    # `Shown` of the code before the change has no `again`: no session hears the pick there.
    picks = getattr(shown, "again", ())
    run = f"lem task again {EXPORT} --reply {reply}"
    assert [(one.reply, one.run) for one in picks] == [(reply, run)]
    assert again_looks(here, fake, (LIVE,)) == []


def again_words_wake_and_are_listed(tmp_path: Path) -> None:
    """Review 1, must-fix 2: his own words on a start again's question that went as nobody, and
    a message of his in answer to it, wake the task's live session once, and its `lem ask show`
    lists both under `again` with his words and no line to run."""
    words = "No, keep it, I fixed the test"
    here, fake, reply = again_picked(tmp_path, None, ThreadAnswer(other=words), words)
    asked = json.loads((here.folder(EXPORT) / "again.json").read_text())["asks"][0]
    later = fake.owner_reply(asked["thread_id"], "Leave it", asked["message_id"])
    assert again_looks(here, fake, (LIVE, LIVE)) == [f"{EXPORT} {LIVE}"]
    shown = show.show(here.where.checkout, EXPORT, fake, CLEARED)
    listed = [(one.reply, one.body, one.run) for one in shown.again]
    assert listed == [(reply, words, None), (later, "Leave it", None)]


def again_words_are_listed_once(tmp_path: Path) -> None:
    """Review 2, must-fix 1: his own words on a start again's question, which no run ends, are
    heard once for the task: `LIVE` lists them, a look then wakes neither `LIVE` nor `CLEARED`,
    the session after a clear, and no later `lem ask show` of either lists them again."""
    words = "No, keep it, I fixed the test"
    here, fake, reply = again_picked(tmp_path, None, ThreadAnswer(other=words), words)
    checkout = here.where.checkout
    first = show.show(checkout, EXPORT, fake, LIVE).again
    assert [(one.reply, one.run) for one in first] == [(reply, None)]
    assert again_looks(here, fake, (LIVE, CLEARED)) == []
    later = [show.show(checkout, EXPORT, fake, one).again for one in (LIVE, CLEARED)]
    assert later == [(), ()]


def listed_runs(here: Here, fake: FakePlannotator, session: str) -> list[object]:
    """What `lem ask show` of `session` lists under `again`: each reply's id and its line."""
    shown = show.show(here.where.checkout, EXPORT, fake, session)
    return [(one.reply, one.run) for one in shown.again]


def again_pick_a_refusal_spent_is_listed_no_more(tmp_path: Path) -> None:
    """Review 3, must-fix 1: once a refusal of its run spent his pick (an ask with no question
    after it), `lem ask show` lists it no more, and after a new question only his pick on
    that one, so no run of the old pick tells him that a newer question replaced it."""
    here, fake, first = again_picked(tmp_path, None)
    assert listed_runs(here, fake, LIVE) == [
        (first, f"lem task again {EXPORT} --reply {first}")
    ]
    again_asked(here, fake, {"at": (fake.clock + timedelta(seconds=30)).isoformat()})
    assert listed_runs(here, fake, LIVE) == []
    thread, block = again_question(here, fake, None)
    second = fake.owner_answers(thread, {block: PICKED}, PICK)
    assert listed_runs(here, fake, LIVE) == [
        (second, f"lem task again {EXPORT} --reply {second}")
    ]


def again_pick_on_a_replaced_question_is_listed_once(tmp_path: Path) -> None:
    """Review 3, must-fix 1, and criterion 5: his pick on the older of two questions, sent after
    the newer went out, is listed with its line once to a session, whose run then says that a
    newer question replaced it; the next `lem ask show` of that session lists it no more."""
    here, fake = again_task(tmp_path)
    thread, older = again_question(here, fake, None)
    again_question(here, fake, None)
    reply = fake.owner_answers(thread, {older: PICKED}, PICK)
    run = f"lem task again {EXPORT} --reply {reply}"
    assert listed_runs(here, fake, LIVE) == [(reply, run)]
    assert listed_runs(here, fake, LIVE) == []


def again_pick_waits_for_a_young_session(tmp_path: Path) -> None:
    """Criterion 4: a session opened 10 s before the look lists his pick itself, so that look
    wakes it not; once it is `SETTLING` old, a look wakes it once and the next one not."""
    here, fake, _ = again_picked(tmp_path, None)
    young = again_looks(here, fake, (LIVE,), LATER - timedelta(seconds=10))
    assert young == []
    from lem.addons.inbox.again_wakes import SETTLING

    settled = again_looks(here, fake, (LIVE, LIVE), LATER - SETTLING)
    assert settled == [f"{EXPORT} {LIVE}"]


def no_session(tmp_path: Path) -> tuple[Here, LookingTerminal, FakePlannotator, str]:
    """C175's task: an Inbox question of export-notes and the owner's reply to it, with no
    session of the task: its workspace, its terminal, the fake Inbox and the reply's id."""
    terminal = with_caller()
    here = here_of(tmp_path / "shop", terminal)
    checkout = here.where.checkout
    fake = FakePlannotator(session=world.SESSION)
    world.inbox_task(checkout)
    line_put(checkout, EXPORT, fake)
    receipt = world.ask_of(checkout).receipt
    assert receipt is not None
    reply = fake.owner_reply(receipt.thread_id, "Yes")
    return here, terminal, fake, reply


def ordinary_wake_opens_a_session(tmp_path: Path) -> None:
    """C175: an ordinary wake (`status`) of a task with no live session opens one."""
    here, terminal, _, _ = no_session(tmp_path)
    woken = waking.wake(here, EXPORT, "status", None, LATER)
    assert (woken.opened, woken.woke) == (True, False)
    assert [one.name for one in terminal.openings] == [EXPORT]


def inbox_wake_opens_none(tmp_path: Path) -> None:
    """C175: an Inbox wake of the same task opens no session, and leaves the owner's reply
    unread by Lem for the next session: no session took or was woken for it, and the next
    session's `lem ask show` lists it."""
    here, terminal, fake, reply = no_session(tmp_path)
    woken = waking.wake(here, EXPORT, "inbox", None, LATER)
    assert (woken.opened, woken.woke, woken.session) == (False, False, None)
    assert (terminal.openings, terminal.told) == ([], [])
    ask = world.ask_of(here.where.checkout)
    assert (ask.woken, ask.handled) == ((), ())
    shown = show.show(here.where.checkout, EXPORT, fake, None)
    assert [one.id for one in shown.replies] == [reply]


ROWS: tuple[tuple[str, Row], ...] = (
    ("C173-ask", lost_receipt_of_an_ask),
    ("C173-entry", lost_receipt_of_an_entry),
    ("C174-ask", reply_wakes_the_asks_task),
    ("C174-entry", reply_wakes_the_entrys_task),
    ("C174-entry-asking-session", reply_to_the_asking_session_wakes_nothing),
    ("C174-entry-clear-and-resume", clear_and_resume_wakes_each_session_once),
    ("C174-unanswered-wake", unanswered_session_gets_no_second_wake),
    ("again-pick-each-session-once", again_pick_wakes_each_session_once),
    (
        "again-pick-to-the-live-session",
        again_pick_to_the_live_session_wakes_only_the_next,
    ),
    ("again-pick-listed-at-start", again_pick_listed_at_start_wakes_nobody),
    ("again-pick-young-session", again_pick_waits_for_a_young_session),
    ("again-words-wake-and-are-listed", again_words_wake_and_are_listed),
    ("again-words-listed-once", again_words_are_listed_once),
    ("again-pick-a-refusal-spent", again_pick_a_refusal_spent_is_listed_no_more),
    (
        "again-pick-on-a-replaced-question",
        again_pick_on_a_replaced_question_is_listed_once,
    ),
    ("C175-status", ordinary_wake_opens_a_session),
    ("C175-inbox", inbox_wake_opens_none),
    *answered_take.ROWS,
)


@pytest.mark.parametrize(
    "row", [row for _, row in ROWS], ids=[name for name, _ in ROWS]
)
def test_inbox(row: Row, tmp_path: Path) -> None:
    row(tmp_path)
