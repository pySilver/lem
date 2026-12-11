"""The review stop keeps its Inbox question and reply across the task's sessions."""

import json
from dataclasses import dataclass, field
from datetime import timedelta
from typing import TYPE_CHECKING

import httpx
import msgspec
import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.inbox import answering
from fakes.mac import FakeMac
from fakes.ports import fake_ports
from lem.addons.inbox import prepare, replies, snapshot, source, store
from lem.addons.inbox import workspace as inbox_workspace
from lem.addons.inbox.away_read import Away
from lem.addons.inbox.messages import Door
from lem.addons.inbox.records import Record, Wait
from lem.app.owner import forge
from lem.app.owner.looking import Looked
from lem.app.sessions.here import Here
from lem.model.landing import merge_approval, review_stop
from lem.model.owner import due, merging, waiting
from lem.model.owner.looks import Look, MergeBasis, Session, Stop
from lem.ports.mac import Presence
from lem.records.record import Record as TaskRecord
from unit.addons.outside.test_review_stop_message import (
    CHANGE,
    COUNTS,
    OPEN,
    QUESTION,
    SLUG,
    WHY,
    at,
    attempt,
    stopped,
)
from unit.landing.merges import WORD
from unit.owner.looked import opened, proposed, read
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

DOOR = Door(running=True, url="http://127.0.0.1:1234")
BOARD = "https://board.test.invalid"
# A Mac the owner used a moment ago, its screen not locked: no move runs.
IN_USE = Presence(idle=timedelta(seconds=5))
QUESTION_ID = "msg-question"
REPLY_ID = "msg-answer"


def here_of(tmp_path: Path) -> Here:
    """The task's folder and Inbox record, on the model ports."""
    where = workspace(tmp_path)
    git = ModelGit(checkout=where.checkout)
    called = Here(where=where, ports=fake_ports(git, LocalForge(remote=git)))
    called.folder(SLUG).mkdir(parents=True)
    return called


def observed(platform: str) -> Look:
    """The same review stop with or without a live task session and its hook ID."""
    if platform == "never-opened":
        return Look(record=stopped())
    has_session = platform in {"opening", "deaf", "live"}
    session = Session(
        live=has_session,
        since=at(9 if platform == "opening" else 0),
        unanswered=platform == "deaf",
    )
    guard = Stop(at=at(4)) if platform == "guard-stopped" else None
    return Look(record=stopped(), session=session, stop=guard)


@pytest.mark.parametrize(
    "platform", ["never-opened", "gone", "guard-stopped", "opening", "deaf"]
)
def test_a_review_stop_asks_in_the_inbox_without_a_live_session_id(
    platform: str, tmp_path: Path
) -> None:
    called = here_of(tmp_path)
    seen = Looked(looks=(observed(platform),), forge=forge.Look())

    (found,) = source.facts(seen, {}, at(10), called.folder)
    assert found.row.kind == "blocked"
    wait = source.wait_of(found)
    assert wait is not None
    assert wait.session is None
    assert wait.asks
    entry = prepare.prepare(called, BOARD, (found,), wait)
    assert entry.payload is not None
    assert entry.payload.body == (
        f"{QUESTION}\n\n{WHY}\n\n{COUNTS}\n\n{OPEN}\n\n{CHANGE}\n\n"
        f"[Open the task on the board]({BOARD}/tasks/{SLUG})"
    )


@pytest.mark.parametrize("must_fix", [2, 0], ids=["stop", "merge"])
def test_an_open_task_shows_the_way_to_restore_its_review_stop_after_an_update(
    tmp_path: Path, must_fix: int
) -> None:
    proposal = replace(
        proposed(green=not must_fix, who="owner"),
        reasons=("the review left 2 must-fix",) if must_fix else (),
    )
    merge_read = read("call")
    look = opened(
        SLUG,
        proposed=proposal,
        reads=(merge_read,),
        standing=merge_approval.granted(
            proposal, ("board", WORD), at(5), review_seen=None
        ),
        archived=(attempt(1, 11, 1), attempt(2, 9, 2)),
        reviews=(replace(attempt(1, must_fix, 3), tip=proposal.tip),),
    )
    saved = msgspec.json.encode(replace(look.record, release="0.4.27"))
    record = msgspec.json.decode(saved, type=TaskRecord)
    closed = replace(
        look,
        record=record,
        session=Session(live=False, since=at(0)),
        basis=MergeBasis(base=proposal.base, tree=merge_read.base_tree),
    )
    assert merging.merge_wait(closed) == "merges"
    step = due.due_of(closed)
    assert step is not None
    assert step.step == ("stop" if must_fix else "merge")
    if not must_fix:
        assert waiting.rows((closed,), now=at(10)) == ()
        return

    (row,) = waiting.rows((closed,), now=at(10))
    assert (row.kind, row.task, row.deaf) == ("session", SLUG, False)

    restored = replace(closed, record=review_stop.blocked(record, at(10)))
    restored_step = due.due_of(restored)
    assert restored_step is not None and restored_step.step == "wait"
    seen = Looked(looks=(restored,), forge=forge.Look())
    (found,) = source.facts(seen, {}, at(10), here_of(tmp_path).folder)
    wait = source.wait_of(found)
    assert wait is not None
    assert (wait.kind, wait.stop_round, wait.asks) == ("blocked", 3, True)


@dataclass
class Served:
    """The Inbox takes a message, then gives back its thread and the owner's reply."""

    sent: list[dict[str, object]] = field(default_factory=list)
    woke: list[str] = field(default_factory=list)
    answered: bool = False
    lost_receipt: bool = False

    def handle(self, request: httpx.Request) -> httpx.Response:
        params = json.loads(request.content)["params"]
        args = params["arguments"]
        if params["name"] == "send_message":
            self.sent.append(args)
            if self.lost_receipt and len(self.sent) == 1:
                raise httpx.ReadTimeout("the Inbox took the message before the timeout")
            result = {"message_id": QUESTION_ID, "thread_id": "thread-stop"}
        else:
            assert params["name"] == "read_thread"
            assert args["message_id"] == QUESTION_ID
            messages = [{"id": QUESTION_ID, "author": {"kind": "agent"}}]
            if self.answered:
                messages.append({"id": REPLY_ID, "author": {"kind": "person"}})
            result = {"thread": {"messages": messages}}
        return httpx.Response(
            200,
            json={"jsonrpc": "2.0", "id": 1, "result": {"structuredContent": result}},
        )

    def wake(self, slug: str) -> bool:
        self.woke.append(slug)
        return True


def deliver(
    called: Here,
    inbox: Served,
    look: Look,
    session: str | None,
    monkeypatch: pytest.MonkeyPatch,
) -> Record:
    """Take the workspace's board look, with the terminal and Inbox at their ports."""
    seen = Looked(looks=(look,), forge=forge.Look())
    live = {SLUG: session} if session else {}
    monkeypatch.setattr(inbox_workspace.here, "bound", lambda _: called)
    monkeypatch.setattr(inbox_workspace.looking, "current", lambda *_: seen)
    monkeypatch.setattr(snapshot, "live_of", lambda *_: live)
    monkeypatch.setattr(replies, "wake", lambda _, __, slug: inbox.wake(slug))
    return inbox_workspace.looked(
        called.where,
        at(10),
        BOARD,
        httpx.MockTransport(answering(inbox.handle)),
        away=Away(mac=FakeMac(said=IN_USE), now=at(10)),
    )


@pytest.mark.parametrize("original", [None, "first"])
def test_the_original_question_carries_an_answer_after_a_new_session_arrives(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, original: str | None
) -> None:
    monkeypatch.setattr(snapshot.door, "status", lambda: DOOR)
    called = here_of(tmp_path)
    inbox = Served()
    gone = observed("gone")
    live = observed("live")
    initial = deliver(called, inbox, live if original else gone, original, monkeypatch)
    assert initial.problem is None
    assert len(inbox.sent) == 1
    assert str(inbox.sent[0]["body"]).startswith(QUESTION)
    assert inbox.sent[0].get("agent_session") == original

    deliver(called, inbox, gone, None, monkeypatch)
    # The first look of the new session still sees no reply. The old question must stay open.
    deliver(called, inbox, live, "next", monkeypatch)
    assert len(inbox.sent) == 1
    assert inbox.woke == []

    inbox.answered = True
    heard = deliver(called, inbox, live, "next", monkeypatch)
    deliver(called, inbox, live, "next", monkeypatch)
    assert inbox.woke == [SLUG]
    assert len(inbox.sent) == 1
    assert heard.entries[0].woke == (REPLY_ID,)
    assert heard.entries[0].sent == initial.entries[0].sent

    record = replace(gone.record, task=replace(gone.record.task, hold=None))
    done = replace(gone, record=record, session=None)
    deliver(called, inbox, done, None, monkeypatch)
    assert len(inbox.sent) == 2
    assert inbox.sent[1]["supersedes"] == [QUESTION_ID]


def test_a_stop_that_ends_after_a_lost_receipt_withdraws_its_question(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(snapshot.door, "status", lambda: DOOR)
    called = here_of(tmp_path)
    inbox = Served(lost_receipt=True)
    gone = observed("gone")
    pending = deliver(called, inbox, gone, None, monkeypatch)
    (entry,) = pending.entries
    assert entry.payload is not None
    assert entry.sent is None
    assert pending.problem is not None and "ReadTimeout" in pending.problem
    assert str(inbox.sent[0]["body"]).startswith(QUESTION)

    record = replace(gone.record, task=replace(gone.record.task, hold=None))
    done = replace(gone, record=record, session=None)
    monkeypatch.setattr(snapshot.door, "status", Door)
    closed = deliver(called, inbox, done, None, monkeypatch)
    assert closed.entries == (entry,)

    monkeypatch.setattr(snapshot.door, "status", lambda: DOOR)
    retired = deliver(called, inbox, done, None, monkeypatch)
    assert retired.entries == ()
    assert retired.problem is None
    sent, retry, withdraw = inbox.sent
    assert retry == sent
    assert withdraw["supersedes"] == [QUESTION_ID]


def test_a_saved_block_note_from_the_release_before_becomes_the_review_question(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(snapshot.door, "status", lambda: DOOR)
    called = here_of(tmp_path)
    seen = observed("never-opened")
    hold = seen.record.task.hold
    assert hold is not None
    old_wait = {
        "key": f"blocked:{SLUG}",
        "task": SLUG,
        "kind": "blocked",
        "since": hold.since.isoformat(),
        "asks": True,
    }
    before = msgspec.json.decode(
        msgspec.json.encode(
            {
                "entries": [
                    {
                        "wait": old_wait,
                        "key": "from-before",
                        "sent": {"message_id": "msg-note"},
                    }
                ]
            }
        ),
        type=Record,
    )
    assert before.entries[0].wait.stop_round is None
    store.write(called.where.state, Record(), before, at(10))

    inbox = Served()
    after = deliver(called, inbox, seen, None, monkeypatch)
    assert [str(one["body"]).splitlines()[0] for one in inbox.sent] == [":::question"]
    (entry,) = after.entries
    written = msgspec.json.decode(msgspec.json.encode(entry.wait))
    assert written.pop("stop_round") == 3
    assert written == {
        **old_wait,
        "since": hold.since.isoformat().replace("+00:00", "Z"),
    }
    assert (
        msgspec.json.decode(msgspec.json.encode(written), type=Wait)
        == before.entries[0].wait
    )
