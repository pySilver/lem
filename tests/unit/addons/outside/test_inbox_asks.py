"""The server's part in the tasks' asks at a look of the Inbox (criteria 1, 7 and 10 of
`docs/plans/2026-12-04-questions-on-plannotator.md`, "Who sends" and "His reply when the session
that asked is gone"): the interview's hold makes no message of the server's; an ask a live
session sent costs no call and is never sent again; with no live session the server sends an ask
with no receipt from its stored message with its own key, runs the effects an answer owes, and
the next live session is woken once for each reply of the owner. The Inbox is the fake port; the
look's own calls go to a stand-in that fails on any call."""

import json
import math
from dataclasses import dataclass, field
from datetime import timedelta
from functools import partial
from typing import TYPE_CHECKING

import httpx
import msgspec
import pytest

from fakes import inbox
from fakes.plannotator import FakePlannotator
from lem.addons.inbox import asks, client, snapshot, source
from lem.addons.inbox.asks_port import ServerInbox
from lem.addons.inbox.delivery import Delivery
from lem.addons.inbox.messages import Door
from lem.addons.inbox.records import Look, Record
from lem.app.asks import recorded, send
from lem.app.decisions.writing import updated
from lem.app.owner import forge, looking
from lem.model.asks import kept
from lem.model.owner import waiting
from lem.model.owner.looks import Look as TaskLook
from lem.model.owner.looks import Session
from lem.records.ask_steps import Due
from lem.records.asks import Sender
from lem.store import places
from unit.asks import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator import Page
    from lem.ports.plannotator_inbox import Message, Sent
    from lem.ports.plannotator_threads import Thread

# The asks of a talk as Lem 0.4.23 sent them to the Inbox, where the server still sends, reads
# and withdraws them after the update (criterion 8 of
# `docs/plans/2026-12-05-one-question-one-place.md`).
pytestmark = pytest.mark.usefixtures("asked_as_before")

# The Inbox runs and has no tailnet address: it takes the ask all the same (criterion 10).
OPEN = Door(running=True, url="http://127.0.0.1:19080", why="no tailnet address")
NOW = world.EARLY + timedelta(minutes=5)
LIVE = Session(live=True, since=world.EARLY)
# The Claude Code id of a session that came after the one that asked.
NEXT = "99999999-8888-4777-8666-555555555555"


@dataclass
class Server:
    """The server's way to the fake Inbox: what it sends, under no session, and the threads it
    reads."""

    fake: FakePlannotator
    sends: list[Message] = field(default_factory=list)
    reads: list[str] = field(default_factory=list)

    def send(self, message: Message) -> Sent:
        self.sends.append(message)
        session, self.fake.session = self.fake.session, None
        try:
            return self.fake.send(message)
        finally:
            self.fake.session = session

    def thread(self, thread_id: str) -> Thread:
        self.reads.append(thread_id)
        return self.fake.thread(thread_id)

    def stop(self, page: Page) -> None:
        self.fake.stop(page)


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    return world.workspace(tmp_path / "shop")


@pytest.fixture
def fake() -> FakePlannotator:
    return FakePlannotator(session=world.SESSION)


def no_call(request: httpx.Request) -> httpx.Response:
    return pytest.fail(f"The rows of this case make no call: {request.content!r}")


def seen_of(checkout: Path, session: Session | None) -> looking.Looked:
    """The board's look at the task, with its session as `session` says."""
    look = TaskLook(record=world.read(checkout), session=session)
    return looking.Looked(looks=(look,), forge=forge.Look())


def looked(
    checkout: Path,
    server: Server,
    session: Session | None,
    live: dict[str, str],
    wakes: list[str] | None = None,
) -> Record:
    """One look of the server at the task, its session as `session` says and its live
    Claude Code id in `live`; each wake goes into `wakes`."""
    woken = [] if wakes is None else wakes
    seen = seen_of(checkout, session)

    def wake(task: str) -> bool:
        woken.append(task)
        return True

    with httpx.Client(transport=httpx.MockTransport(no_call)) as http:
        delivery = Delivery(
            state=checkout / places.STATE,
            now=NOW,
            service=client.Inbox(opened=OPEN, cwd=checkout, http=http, until=math.inf),
            wake=wake,
            prepare=lambda wait: pytest.fail(f"No row of the case sends: {wait}"),
            saved=Record(),
            asks=partial(asks.acted, port=server, looks=seen.looks, live=live),
        )
        return delivery.run(Look(now=NOW, door=OPEN, waits=()), live)


def written(checkout: Path, tmp_path: Path, text: str = world.TWO_ASK) -> str:
    """An ask the session wrote and never sent, as its session stopped: its id."""
    path = world.ask_file(tmp_path / "session", text)
    asked = recorded.Asked(path=path, claude=world.SESSION)
    state = checkout / places.STATE
    return recorded.written(state, world.SLUG, asked, text).ask.id


def openers(body: str) -> list[str]:
    return [line for line in body.split("\n") if line.startswith(":::question")]


def test_criterion_1_three_ready_questions_are_the_sessions_one_message_and_no_note(
    checkout: Path,
    fake: FakePlannotator,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The interview of export-notes-in-order has three ready questions: the session sends
    them as one message with three blocks; the server's look makes no wait for the interview's
    hold, sends nothing and reads no thread, and no message says that the task waits for the
    owner."""
    world.task(checkout)
    world.put_ask(checkout, fake, world.ask_file(tmp_path / "s", world.INTERVIEW_ASK))
    live = {world.SLUG: world.SESSION}
    seen = seen_of(checkout, LIVE)
    rows = waiting.rows(seen.looks, now=NOW)
    assert [row.kind for row in rows] == ["held"]
    facts = source.facts(seen, live, NOW)
    assert [source.wait_of(found) for found in facts] == [None]
    monkeypatch.setattr(snapshot.door, "status", lambda: OPEN)
    look = snapshot.look_of(facts, seen, NOW, frozenset(), paged=frozenset())
    assert look.waits == ()
    server = Server(fake)
    record = looked(checkout, server, LIVE, live)
    assert (server.sends, server.reads, record.entries) == ([], [], ())
    (only,) = [message for _, message in fake.messages]
    assert openers(only.body) == [":::question", ":::question", ":::question-multi"]
    for prompt, guess in (
        ("Which export form?", "Recommended: A"),
        ("Keep the empty cell for a missing note?", "Recommended: Yes"),
        ("Which columns does the export keep?", "Recommended: Date and Title"),
    ):
        assert prompt in only.body and guess in only.body
    assert "waits for the owner" not in only.body
    assert fake.posts[0][1].author.session == world.SESSION


def test_criterion_7_step_2_an_ask_with_a_receipt_is_never_sent_again(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    """The live session sent its ask: the server's look sends no copy and reads no thread,
    while the session lives and after it stopped."""
    world.task(checkout)
    world.put_ask(checkout, fake, world.ask_file(tmp_path / "s", world.TWO_ASK))
    server = Server(fake)
    looked(checkout, server, LIVE, {world.SLUG: world.SESSION})
    looked(checkout, server, None, {})
    assert (server.sends, server.reads) == ([], [])
    assert len(fake.messages) == 1


def test_criterion_7_step_4_with_no_live_session_the_server_sends_and_the_next_session_is_woken(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    """The session wrote its ask and stopped before the send. With no live session, the server
    sends the ask's stored message with its own key, and its receipt goes into the ask. His
    reply "A" wakes the task's next session once, and the ask keeps the reply's id; a second
    reply wakes it once more."""
    world.task(checkout)
    ask_id = written(checkout, tmp_path)
    ask = world.ask_of(checkout)
    assert ask.receipt is None
    server = Server(fake)
    looked(checkout, server, None, {})
    state = checkout / places.STATE
    (message,) = server.sends
    assert message == send.message_of((state, world.SLUG), ask)
    assert message.idempotency_key == f"lem-{world.SLUG}-{ask_id}"
    stored = world.folder_of(checkout) / ask.path
    assert message.body == stored.read_text(encoding="utf-8")
    sent = world.ask_of(checkout)
    assert sent.receipt is not None
    assert sent.receipt.sender == Sender(by="server")
    assert sent.receipt.message_id == fake.messages[0][0].message_id
    assert [one.key for one in sent.questions] == ["q-1", "q-2"]
    assert fake.posts[0][1].author.session is None
    looked(checkout, server, None, {})
    assert len(server.sends) == 1
    reply = fake.owner_reply(sent.receipt.thread_id, "A")
    wakes: list[str] = []
    looked(checkout, server, LIVE, {world.SLUG: NEXT}, wakes)
    assert wakes == [world.SLUG]
    assert server.reads == [sent.receipt.thread_id]
    assert world.ask_of(checkout).woken == (reply,)
    looked(checkout, server, LIVE, {world.SLUG: NEXT}, wakes)
    assert wakes == [world.SLUG]
    later = fake.owner_reply(sent.receipt.thread_id, "and keep the cell")
    looked(checkout, server, LIVE, {world.SLUG: NEXT}, wakes)
    assert wakes == [world.SLUG, world.SLUG]
    assert world.ask_of(checkout).woken == (reply, later)


def test_his_reply_to_an_ask_of_a_session_that_is_gone_wakes_the_live_one_once(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    """The session that asked is gone and the next one runs: his reply wakes it once, by the
    sender's Claude Code id the ask keeps. While the session that asked still runs, the look
    makes no call for its ask."""
    world.task(checkout)
    world.put_ask(checkout, fake, world.ask_file(tmp_path / "s", world.TWO_ASK))
    ask = world.ask_of(checkout)
    assert ask.receipt is not None
    reply = fake.owner_reply(ask.receipt.thread_id, "A", ask.receipt.message_id)
    server = Server(fake)
    wakes: list[str] = []
    looked(checkout, server, LIVE, {world.SLUG: world.SESSION}, wakes)
    assert (server.reads, wakes) == ([], [])
    looked(checkout, server, LIVE, {world.SLUG: NEXT}, wakes)
    looked(checkout, server, LIVE, {world.SLUG: NEXT}, wakes)
    assert wakes == [world.SLUG]
    assert world.ask_of(checkout).woken == (reply,)


def test_a_send_the_inbox_took_just_before_the_session_stopped_is_returned_not_posted_twice(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    """The Inbox took the session's send, and the session stopped before it wrote the
    receipt. The server's send with the same key returns that message: the thread holds one
    message, and its receipt goes into the ask."""
    world.task(checkout)
    written(checkout, tmp_path)
    state = checkout / places.STATE
    taken = fake.send(send.message_of((state, world.SLUG), world.ask_of(checkout)))
    server = Server(fake)
    looked(checkout, server, None, {})
    assert len(server.sends) == 1
    assert len(fake.messages) == 1
    assert len(fake.thread(taken.thread_id).messages) == 1
    receipt = world.ask_of(checkout).receipt
    assert receipt is not None and receipt.message_id == taken.message_id


def test_a_replayed_send_keeps_the_receipt_on_record(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    """The server sent the ask; a session's send with the same key comes back as the server's
    message, and the receipt on record, which names the server, stays as it is."""
    world.task(checkout)
    written(checkout, tmp_path)
    looked(checkout, Server(fake), None, {})
    before = world.ask_of(checkout).receipt
    state = checkout / places.STATE
    ask = world.ask_of(checkout)
    unsent = msgspec.structs.replace(ask, receipt=None)
    again = send.sent(fake, (state, world.SLUG), unsent, Sender(by="session"), NOW)
    assert again.receipt == before
    assert len(fake.messages) == 1


def test_with_no_live_session_the_server_runs_the_effects_an_answer_owes(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    """An answer owes the withdrawal of its question in the Inbox, and the Inbox stopped before
    it ran. While a session lives, it runs it; with none, the server's look runs it with its
    key, and the ask owes nothing after it."""
    world.task(checkout)
    world.put_ask(checkout, fake, world.ask_file(tmp_path / "s", world.TWO_ASK))
    ask = world.ask_of(checkout)
    assert ask.receipt is not None
    named = f"{ask.receipt.message_id}/q-1"
    due = Due(
        effect="withdraw",
        supersedes=(named,),
        idempotency_key=f"lem-{world.SLUG}-{ask.id}-1-withdrawn",
        body="The owner answered A on the page.",
        since=NOW,
    )
    owing = msgspec.structs.replace(ask, due=(due,))
    updated(checkout / places.STATE, world.SLUG, partial(kept.kept, ask=owing))
    server = Server(fake)
    looked(checkout, server, LIVE, {world.SLUG: world.SESSION})
    assert server.sends == [] and world.ask_of(checkout).due == (due,)
    looked(checkout, server, None, {})
    (withdrawal,) = server.sends
    assert withdrawal.supersedes == (named,)
    assert withdrawal.idempotency_key == due.idempotency_key
    assert fake.states[named] == "superseded"
    assert world.ask_of(checkout).due == ()


def test_a_task_with_an_ask_that_waits_makes_the_look_needed() -> None:
    """With nothing else waiting, an ask that waits makes the server look; a task that ended
    does not, unless one of its asks owes an effect."""
    from fakes.records import record
    from lem.records.asks import Ask, Question

    question = Question(number=1, block="question-text", prompt="Which name?")
    ask = Ask(
        id="q1-20260101T090000Z",
        kind="line",
        path="ask/q1-20260101T090000Z/question.md",
        digest="d",
        title="The name",
        thread="shop",
        idempotency_key="lem-shop-q1-20260101T090000Z",
        asked=NOW,
        questions=(question,),
    )

    def seen(status: str, one: Ask = ask) -> looking.Looked:
        made = record("shop", status=status)
        task = msgspec.structs.replace(made.task, asks=(one,))
        look = TaskLook(record=msgspec.structs.replace(made, task=task))
        return looking.Looked(looks=(look,), forge=forge.Look())

    assert asks.pending(seen("shaping"))
    assert not asks.pending(seen("dropped"))
    due = Due(effect="withdraw", supersedes=("m/q-1",), since=NOW)
    owing = msgspec.structs.replace(ask, due=(due,))
    assert asks.pending(seen("dropped", owing))


def answering(
    calls: list[dict[str, object]], result: dict[str, object]
) -> httpx.MockTransport:
    def request(sent: httpx.Request) -> httpx.Response:
        call = json.loads(sent.content)["params"]
        calls.append(call)
        reply = {"jsonrpc": "2.0", "id": 1, "result": {"structuredContent": result}}
        return httpx.Response(200, json=reply)

    return httpx.MockTransport(inbox.answering(request))


def test_the_servers_send_and_read_name_no_session_and_read_the_inboxs_receipt(
    tmp_path: Path,
) -> None:
    """The server's way to an ask's thread: a send names no session and the main checkout's
    project, with the ask's key; a read peeks with every message, and both give the port's
    records."""
    from lem.ports.plannotator_inbox import Message

    receipt: dict[str, object] = {
        "message_id": "msg_1",
        "thread_id": "msg_1",
        "new_thread": True,
        "thread_name": "shop",
        "url": "http://localhost:4600/#thread=msg_1",
        "questions": [{"key": "q-1", "kind": "single", "prompt": "Which form?"}],
        "replayed": True,
    }
    calls: list[dict[str, object]] = []
    message = Message(thread="shop", body="# Form", idempotency_key="lem-shop-q1-x")
    with httpx.Client(transport=answering(calls, receipt)) as http:
        service = client.Inbox(opened=OPEN, cwd=tmp_path, http=http, until=math.inf)
        port = ServerInbox(service=service, pages=FakePlannotator())
        sent = port.send(message)
    assert (sent.message_id, sent.replayed, sent.questions[0].key) == (
        "msg_1",
        True,
        "q-1",
    )
    (call,) = calls
    given = call["arguments"]
    assert isinstance(given, dict)
    assert "agent_session" not in given
    assert given["project_path"] == str(tmp_path)
    assert given["idempotency_key"] == "lem-shop-q1-x"
    thread: dict[str, object] = {
        "thread": {
            "thread_id": "msg_1",
            "messages": [
                {
                    "id": "msg_1",
                    "author": {"kind": "agent", "host": None, "session": None},
                    "body": "# Form",
                    "reply_to": None,
                    "created_at": "2026-12-04T10:00:00.000Z",
                    "attachments": [{"path": "/private/tmp/t/inbox/Q/criteria.md"}],
                }
            ],
        }
    }
    calls.clear()
    with httpx.Client(transport=answering(calls, thread)) as http:
        service = client.Inbox(opened=OPEN, cwd=tmp_path, http=http, until=math.inf)
        read = ServerInbox(service=service, pages=FakePlannotator()).thread("msg_1")
    (call,) = calls
    assert call["name"] == "read_thread"
    meta = call["_meta"]
    assert isinstance(meta, dict) and meta["ai.plannotator/inbox-peek"] is True
    assert read.messages[0].attachments[0].path.endswith("/inbox/Q/criteria.md")
