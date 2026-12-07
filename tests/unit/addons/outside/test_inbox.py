"""Inbox rules and the real HTTP adapter, with a local wire stand-in."""

import json
import math
from typing import TYPE_CHECKING

import httpx
import msgspec
import pytest

from fakes import inbox, records
from lem.addons.inbox import (
    body,
    client,
    door,
    merges,
    note,
    payload,
    rules,
    source,
    store,
)
from lem.addons.inbox.delivery import Delivery
from lem.addons.inbox.messages import Door, Payload, Sent
from lem.addons.inbox.records import Entry, Look, Record, Wait
from lem.addons.inbox.week import Local
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.owner.looks import Look as TaskLook
from lem.model.owner.looks import Row, Session
from lem.records.holds import OwnerHold, ReleaseHold
from lem.store import guard

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.snapshot import Snapshot
    from lem.app.owner import looking
    from lem.model.owner.looks import Kind
    from lem.records.base import Moment
    from lem.records.landing.merge import Refused
    from lem.records.landing.record import Landing
    from lem.records.record import Record as TaskRecord

OPEN = Door(
    running=True, url="http://127.0.0.1:19080", tailnet_url="https://phone.test.invalid"
)
CLOSED = msgspec.structs.replace(OPEN, tailnet_url=None, why="no tailnet address")
STOPPED = Door(why="not running")
NOW = clock.now()
# One look later: a wait that began at NOW goes then.
LATER = NOW + rules.HOLD
WAIT = Wait(
    key="breaker:shop",
    task="shop",
    kind="breaker",
    since=NOW,
    asks=True,
    session="first",
)
NOTE = Wait(key="session:shop", task="shop", kind="session", since=NOW)
# The task's live session is the one that asked.
LIVE = {"shop": "first"}
# The machine and its local time, which the weekly digest reads before the look.
LOCAL = Local(host="studio", at=NOW)


def prepare(wait: Wait) -> Entry:
    """The exact body remains on disk when a request loses its response."""
    key = "stable-key"
    return Entry(
        wait=wait,
        key=key,
        payload=Payload(
            body="Read the case",
            idempotency_key=key,
            project_path="/synthetic",
            thread=wait.task,
            subject="Question for the owner",
        ),
    )


def seen(
    *waits: Wait,
    opened: Door = OPEN,
    behind: frozenset[str] = frozenset(),
    held: frozenset[str] = frozenset(),
    now: Moment = LATER,
    read: frozenset[str] = frozenset(),
    tasks: frozenset[str] | None = None,
) -> Look:
    return Look(
        now=now,
        door=opened,
        waits=waits,
        behind=behind,
        held=held,
        read=read,
        open=tasks,
    )


def receipt(document: dict[str, object], *, stream: bool = False) -> httpx.Response:
    reply = {"jsonrpc": "2.0", "id": 1, "result": document}
    if stream:
        return httpx.Response(
            200,
            headers={"Content-Type": "text/event-stream"},
            text=f"event: message\ndata: {json.dumps(reply)}\n\n",
        )
    return httpx.Response(200, json=reply)


def test_door_status_and_loopback_boundary(tmp_path: Path) -> None:
    assert door.read(msgspec.json.encode(OPEN)) == OPEN
    named = msgspec.structs.replace(OPEN, url="http://plannotator.localhost:50026/")
    assert door.read(msgspec.json.encode(named)).running
    assert door.endpoint(named.url) == "http://127.0.0.1:50026/mcp"
    assert door.endpoint(OPEN.url) == "http://127.0.0.1:19080/mcp"
    assert door.read(msgspec.json.encode(CLOSED)).why == "no tailnet address"
    assert door.read(b"unreadable").why == "failed"
    assert door.stopped(1, "").why == "not running"
    assert door.stopped(2, "").why == "not answering"
    for invalid in (
        "http://127.0.0.1:4536",
        "http://127.0.0.1:4537",
        "https://outside.invalid:19080",
        "http://user@127.0.0.1:19080",
        "http://plannotator.localhost.invalid:19080",
        "https://plannotator.localhost:19080",
    ):
        blocked = msgspec.structs.replace(OPEN, url=invalid)
        assert not door.read(msgspec.json.encode(blocked)).running
        with httpx.Client(
            transport=httpx.MockTransport(
                lambda request: pytest.fail("Unexpected request")
            )
        ) as http:
            service = client.Inbox(
                opened=blocked, cwd=tmp_path, http=http, until=math.inf
            )
            pending = prepare(WAIT).payload
            assert pending is not None
            with pytest.raises(Refusal):
                service.send(pending, WAIT.session)


def test_the_door_gates_new_sends_and_preserves_held_entries() -> None:
    entry = prepare(WAIT)
    assert rules.decide(seen(WAIT), ()).send == (WAIT,)
    assert not rules.decide(seen(WAIT, opened=STOPPED), ()).send
    assert rules.decide(seen(held=frozenset((WAIT.key,))), (entry,)) == rules.Actions()
    assert rules.decide(seen(WAIT, opened=STOPPED), (entry,)) == rules.Actions()
    assert rules.decide(seen(WAIT), (entry,)).retry == (entry,)
    assert rules.decide(seen(), (entry,)).forget == (entry,)


def test_criterion_10_a_running_inbox_with_no_tailnet_address_takes_the_question() -> (
    None
):
    """The Inbox runs and has no tailnet address: the question goes to it all the same, and a
    lost send is retried; only an Inbox that does not run takes nothing."""
    entry = prepare(WAIT)
    assert rules.can_send(seen(opened=CLOSED))
    assert rules.decide(seen(WAIT, opened=CLOSED), ()).send == (WAIT,)
    assert rules.decide(seen(WAIT, opened=CLOSED), (entry,)).retry == (entry,)
    assert not rules.can_send(seen(opened=STOPPED))


def test_a_new_wait_goes_one_look_after_it_began_so_an_answer_at_the_mac_buzzes_no_phone() -> (
    None
):
    from datetime import timedelta

    from lem.addons.inbox import schedule

    assert timedelta(seconds=schedule.INTERVAL) == rules.HOLD
    assert not rules.decide(seen(WAIT, now=NOW), ()).send
    early = NOW + rules.HOLD - timedelta(seconds=1)
    assert not rules.decide(seen(WAIT, now=early), ()).send
    assert rules.decide(seen(WAIT, now=LATER), ()).send == (WAIT,)
    # A wait that ended at the Mac before its look leaves nothing to send or withdraw.
    assert rules.decide(seen(now=LATER), ()) == rules.Actions()


def test_failed_send_retries_the_same_payload_and_wakes_no_session(
    tmp_path: Path,
) -> None:
    state = tmp_path / "state"
    guard.writable(state)
    requests: list[dict[str, object]] = []
    wakes: list[str] = []

    def wake(task: str) -> bool:
        wakes.append(task)
        return True

    def request(sent: httpx.Request) -> httpx.Response:
        document = json.loads(sent.content)
        assert sent.url.path == "/mcp" and sent.url.host == "127.0.0.1"
        assert document["method"] == "tools/call"
        assert document["params"]["name"] == "send_message"
        expected = document["params"]["arguments"]
        assert expected["agent_host"] == "claude-code"
        assert expected["agent_session"] == "first"
        assert expected["project_path"] == "/synthetic"
        assert expected["thread"] == "shop"
        assert store.read(state).entries[0].payload is not None
        requests.append(document)
        if len(requests) == 1:
            raise httpx.ReadTimeout("test")
        return receipt(
            {"structuredContent": {"message_id": "msg_1", "url": "/thread/1"}},
            stream=True,
        )

    with httpx.Client(transport=httpx.MockTransport(inbox.answering(request))) as http:
        service = client.Inbox(opened=OPEN, cwd=tmp_path, http=http, until=math.inf)
        first = Delivery(
            state=state,
            now=NOW,
            service=service,
            wake=wake,
            prepare=prepare,
            saved=Record(),
        )
        failed = first.run(seen(WAIT), LIVE)
        assert failed.problem and failed.entries[0].payload is not None
        assert wakes == []
        second = Delivery(
            state=state,
            now=NOW,
            service=service,
            wake=wake,
            prepare=prepare,
            saved=store.read(state),
        )
        done = second.run(seen(WAIT), LIVE)
        assert len(requests) == 2 and requests[0] == requests[1]
        assert done.entries[0].payload is None and done.entries[0].sent is not None
        assert done.problem is None
        assert second.run(seen(WAIT), LIVE) == done
    assert wakes == []


def test_replaced_or_answered_questions_and_new_session_reply(tmp_path: Path) -> None:
    state = tmp_path / "state"
    guard.writable(state)
    calls: list[dict[str, object]] = []
    wakes: list[str] = []
    kind = "shape"

    def wake(task: str) -> bool:
        wakes.append(task)
        return True

    def request(sent: httpx.Request) -> httpx.Response:
        call = json.loads(sent.content)["params"]
        calls.append(call)
        if call["name"] == "read_thread":
            assert "agent_session" not in call["arguments"]
            assert call["_meta"]["ai.plannotator/inbox-peek"] is True
            return receipt(
                {
                    "structuredContent": {
                        "thread": {
                            "messages": [
                                {"id": "msg_1", "author": {"kind": "agent"}},
                                {"id": "reply", "author": {"kind": "person"}},
                                {"id": "agent", "author": {"kind": "agent"}},
                            ]
                        }
                    }
                }
            )
        if "supersedes" in call["arguments"]:
            assert call["arguments"]["agent_session"] == "first"
            assert call["arguments"]["reply_to"] == "msg_1"
            if kind == "shape":
                return receipt(
                    {
                        "isError": True,
                        "content": [{"text": "invalid_supersedes: wrong shape"}],
                    }
                )
            if kind == "answered":
                return receipt(
                    {
                        "isError": True,
                        "content": [
                            {
                                "text": "invalid_supersedes: supersedes msg_1: that message has no open questions."
                            }
                        ],
                    }
                )
        return receipt(
            {"structuredContent": {"message_id": "msg_1", "url": "/thread/1"}}
        )

    with httpx.Client(transport=httpx.MockTransport(inbox.answering(request))) as http:
        service = client.Inbox(opened=OPEN, cwd=tmp_path, http=http, until=math.inf)
        delivery = Delivery(
            state=state,
            now=NOW,
            service=service,
            wake=wake,
            prepare=prepare,
            saved=Record(),
        )
        delivery.run(seen(WAIT), {})
        replacement = msgspec.structs.replace(WAIT, session="second")
        new = delivery.run(seen(replacement), {"shop": "second"})
        assert new.entries[0].wait == WAIT and new.entries[0].woke == ("reply",)
        assert new.problem
        delivery.run(seen(replacement), {"shop": "second"})
        assert wakes == ["shop"]
        refused = delivery.run(seen(replacement), {})
        assert refused.entries[0].wait == WAIT and refused.problem
        kind = "answered"
        removed = delivery.run(seen(), {})
        assert not removed.entries and removed.problem is None
    sent = [call for call in calls if call["name"] == "send_message"]
    # The question, then a withdrawal at each of the four looks after it.
    assert len(sent) == 5


def test_note_needs_no_agent_and_no_withdrawal(tmp_path: Path) -> None:
    state = tmp_path / "state"
    guard.writable(state)
    calls = []

    def request(sent: httpx.Request) -> httpx.Response:
        given = json.loads(sent.content)["params"]
        calls.append(given)
        assert "agent_session" not in given["arguments"]
        return receipt(
            {"structuredContent": {"message_id": "note", "url": "/thread/note"}}
        )

    with httpx.Client(transport=httpx.MockTransport(inbox.answering(request))) as http:
        delivery = Delivery(
            state=state,
            now=NOW,
            service=client.Inbox(opened=OPEN, cwd=tmp_path, http=http, until=math.inf),
            wake=lambda task: pytest.fail("A note must not wake a session"),
            prepare=prepare,
            saved=Record(),
        )
        assert delivery.run(seen(NOTE), {}).entries[0].sent
        assert not delivery.run(seen(), {}).entries
        assert len(calls) == 1


def fact(kind: Kind, *, claude: str | None = "first") -> source.RowFacts:
    record = records.record("shop")
    task = msgspec.structs.replace(record.task, ask="Repair the export")
    row = Row(
        kind=kind,
        key=f"{kind}:shop",
        task="shop",
        since=NOW,
        why="The export is blocked",
    )
    return source.RowFacts(
        row=row,
        look=TaskLook(
            record=msgspec.structs.replace(record, task=task),
            session=Session(live=True, since=NOW),
        ),
        claude=claude,
        now=NOW,
    )


def test_question_and_note_words_and_the_link() -> None:
    for kind, expected in (
        ("breaker", ("Help", "Park", "Drop")),
        ("plan", ("Build", "Drop")),
        ("blocked", ("What should the session", "The export is blocked")),
        ("held", ("waits for the owner", "The export is blocked")),
    ):
        found = fact(kind)
        waiting = source.wait_of(found)
        assert waiting and waiting.session == "first"
        drafted = payload.message(
            waiting,
            found,
            "/repo",
            "https://board.test.invalid/task",
            payload.Material(plan="plan.md"),
        )
        assert drafted.payload
        assert all(word in drafted.payload.body for word in expected)
        assert "https://board.test.invalid/task" in drafted.payload.body
        assert drafted.payload.attachments == (("plan.md",) if kind == "plan" else ())
    assert source.wait_of(fact("breaker", claude=None)) is None
    gone = fact("stopped")
    assert "replacement" in note.note(gone)
    unread = msgspec.structs.replace(
        gone, row=msgspec.structs.replace(gone.row, unread=True)
    )
    said = note.note(unread)
    assert said.startswith(
        "Lem saw no event of the task for 45 minutes, nor in the 10 minutes after it asked "
        "the session for its status, and it cannot read that session."
    )
    assert "The owner can look at the session at the Mac" in said
    assert "stopped" not in said
    assert said.index("look at the session") < said.index("open a fresh one")
    release = ReleaseHold(
        began="older", running="new", say="The owner must drop and resume", since=NOW
    )
    stopped = msgspec.structs.replace(
        fact("blocked"),
        row=msgspec.structs.replace(fact("blocked").row, say=release.say),
    )
    stop_wait = source.wait_of(stopped)
    assert stop_wait and stop_wait.session is None
    assert note.note(stopped) == release.say
    order = fact("held")
    task = msgspec.structs.replace(
        order.look.record.task,
        hold=OwnerHold(on="order", line="A predecessor is ambiguous", since=NOW),
    )
    ordering = msgspec.structs.replace(
        order,
        look=msgspec.structs.replace(
            order.look, record=msgspec.structs.replace(order.look.record, task=task)
        ),
    )
    assert "Which task should shop wait for?" in body.question(ordering)


def test_reviewed_merge_binds_the_question_to_the_full_commit() -> None:
    eligible = merge_case()
    tip = "b" * 40
    ready = source.wait_of(eligible)
    assert ready and ready.tip == tip and ready.session == "first"
    shown = body.question(eligible)
    for expected in (
        tip,
        "Check the labels.",
        "https://forge.test.invalid/pull/3",
        "- [ ] Merge",
        "- [ ] Not now",
    ):
        assert expected in shown
    landing = eligible.look.record.landing
    assert landing
    stale = with_landing(eligible, msgspec.structs.replace(landing, reads=()))
    asking = source.wait_of(stale)
    assert asking and not asking.session and not asking.asks


def test_held_keys_match_breakers_and_plans_while_a_session_works() -> None:
    from lem.addons.inbox import held
    from lem.app.owner import forge, looking
    from lem.records.holds import BreakerHold

    record = records.record(
        "shop", status="building", hold=BreakerHold(number=4, since=NOW)
    )
    plan = records.record(
        "site",
        status="planned",
        hold=OwnerHold(on="plan", line="Review the plan", since=NOW),
    )
    busy = Session(live=True, working=True, since=NOW)
    looked = looking.Looked(
        looks=(
            TaskLook(record=record, session=busy),
            TaskLook(record=plan, session=busy),
        ),
        forge=forge.Look(),
    )
    assert held.keys(looked) == {"breaker:shop:4", "plan:site"}


def test_poll_isolated_per_workspace_and_skips_unknown_sessions(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from lem.addons.inbox import schedule, workspace
    from lem.app.owner import forge, looking
    from lem.store.places import Workspace

    class Bound:
        """The duty's disposable owner view."""

    projects = tuple(
        Workspace(
            checkout=tmp_path / name,
            lem=tmp_path / name / ".lem",
            state=tmp_path / name / ".lem" / "state",
        )
        for name in ("first", "second")
    )
    monkeypatch.setattr(workspace.here, "bound", lambda folder: Bound())
    monkeypatch.setattr(
        workspace.looking,
        "current",
        lambda called, now: looking.Looked(
            looks=(),
            forge=forge.Look(),
            unknown="terminal unavailable",
        ),
    )
    monkeypatch.setattr(
        workspace.door,
        "status",
        lambda: pytest.fail("Unknown sessions must skip the Inbox"),
    )
    link = "https://board.test.invalid"
    assert workspace.tick(projects[1], NOW, link, local=LOCAL) == Record()
    assert not projects[1].state.exists()
    real_tick = workspace.tick

    def fail_first(target: Workspace, now: Moment, url: str, *, local: Local) -> Record:
        if target.checkout == projects[0].checkout:
            raise Refusal("offline", "first checkout failed", "open the board")
        return real_tick(target, now, url, local=local)

    monkeypatch.setattr(schedule.workspace, "tick", fail_first)
    reports = []
    schedule.cycle(
        lambda: tuple(
            schedule.Target(where=target, url=link, host="studio")
            for target in projects
        ),
        lambda name, why: reports.append((name, why)),
    )
    assert reports == [
        ("*", None),
        ("first", "first checkout failed"),
        ("second", None),
    ]


def test_an_idle_inbox_with_a_damaged_record_is_no_duty_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from lem.addons.inbox import workspace
    from lem.app.owner import forge, looking
    from lem.store.places import Workspace

    target = Workspace(
        checkout=tmp_path,
        lem=tmp_path / ".lem",
        state=tmp_path / ".lem" / "state",
    )
    monkeypatch.setattr(workspace.here, "bound", lambda folder: object())

    unread = ("Lem omitted tasks/broken/task.json: the record does not read.",)

    def seen() -> looking.Looked:
        return looking.Looked(looks=(), forge=forge.Look(), unread=unread)

    def waiting() -> looking.Looked:
        from lem.records.holds import BreakerHold

        held = records.record(
            "shop", status="building", hold=BreakerHold(number=1, since=NOW)
        )
        return looking.Looked(
            looks=(TaskLook(record=held),),
            forge=forge.Look(),
            unread=unread,
        )

    monkeypatch.setattr(workspace.looking, "current", lambda *_: seen())
    link = "https://board.test.invalid"
    assert workspace.tick(target, NOW, link, local=LOCAL) == Record()
    monkeypatch.setattr(workspace.looking, "current", lambda *_: waiting())
    with pytest.raises(Refusal) as refused:
        workspace.tick(target, NOW, link, local=LOCAL)
    assert refused.value.code == "unread-task-record"


def test_unsent_rows_and_forked_sessions_do_not_receive_questions(
    tmp_path: Path,
) -> None:
    from fakes import sessions as on_record
    from fakes.forge import LocalForge
    from fakes.git import ModelGit
    from fakes.ports import fake_ports
    from lem.addons.inbox.live import claude_of
    from lem.app.sessions.here import Here
    from lem.records.sessions import SessionLine
    from lem.store import places

    state = tmp_path / ".lem" / "state"
    guard.writable(state)
    git = ModelGit(checkout=tmp_path)
    here = Here(
        where=places.Workspace(checkout=tmp_path, lem=state.parent, state=state),
        ports=fake_ports(git, LocalForge(remote=git)),
    )
    folder = here.folder("shop")
    folder.mkdir(parents=True)
    live = fact("breaker").look
    on_record.append(
        folder,
        SessionLine(
            at=NOW,
            source="startup",
            claude="live",
            transcript="/synthetic/live.jsonl",
            task="shop",
        ),
    )
    on_record.append(
        folder,
        SessionLine(
            at=NOW,
            source="fork",
            claude="fork",
            transcript="/synthetic/fork.jsonl",
            task="shop",
        ),
    )
    assert claude_of(here, live) == "live"
    assert live.session is not None
    deaf = msgspec.structs.replace(live.session, unanswered=True)
    assert claude_of(here, msgspec.structs.replace(live, session=deaf)) is None
    read = fact("review").row
    merge = fact("merge").row
    breaker = fact("breaker").row
    note_row = fact("session").row
    assert source.eligible_rows((read, merge, breaker)) == (merge, breaker)
    assert source.eligible_rows((read, merge, breaker, note_row)) == (note_row,)


def merge_case() -> source.RowFacts:
    from lem.records.landing.propose import MergeRead, Proposed
    from lem.records.landing.record import Landing, Pull

    found = fact("merge")
    tip, base = "b" * 40, "a" * 40
    proposal = Proposed(tip=tip, base=base, at=NOW, green=True, who_acts="owner")
    review = MergeRead(
        tip=tip,
        base=base,
        base_tree=base,
        verdict="call",
        why="Check the labels.",
        at=NOW,
    )
    landing = Landing(
        phase="open",
        proposed=proposal,
        reads=(review,),
        pull=Pull(
            number=3, title="Repair export", url="https://forge.test.invalid/pull/3"
        ),
    )
    record = found.look.record
    return with_record(
        found,
        msgspec.structs.replace(
            record,
            task=msgspec.structs.replace(record.task, status="open"),
            landing=landing,
        ),
    )


def with_record(found: source.RowFacts, record: TaskRecord) -> source.RowFacts:
    return msgspec.structs.replace(
        found, look=msgspec.structs.replace(found.look, record=record)
    )


def with_landing(found: source.RowFacts, landing: Landing) -> source.RowFacts:
    return with_record(
        found, msgspec.structs.replace(found.look.record, landing=landing)
    )


def forge_refusal(tip: str) -> Refused:
    from lem.records.landing.merge import Refused

    return Refused(
        tip=tip,
        source="github",
        kind="rule",
        by="owner",
        at=NOW,
        line="GitHub requires a second approval.",
    )


def merge_poll(
    found: source.RowFacts, saved: tuple[Entry, ...] = ()
) -> tuple[Wait, rules.Actions]:
    wait = source.wait_of(found)
    assert wait is not None
    return wait, rules.decide(seen(wait), saved)


def sent_wait(wait: Wait) -> Entry:
    from lem.addons.inbox.messages import Sent

    return Entry(wait=wait, key="stable-key", sent=Sent(message_id="old", url="/old"))


def test_new_review_on_same_tip_withdraws_and_replaces_the_question(
    tmp_path: Path,
) -> None:
    found = merge_case()
    original, _ = merge_poll(found)
    old = sent_wait(original)
    landing = found.look.record.landing
    assert landing
    refreshed = msgspec.structs.replace(
        landing.reads[0],
        base="c" * 40,
        base_tree="d" * 40,
        base_call="safe",
        why="Check the tax change.",
    )
    changed = with_landing(
        found, msgspec.structs.replace(landing, reads=(*landing.reads, refreshed))
    )
    updated, actions = merge_poll(changed, (old,))
    assert (updated.tip, updated.since, updated.session) == (
        original.tip,
        original.since,
        original.session,
    )
    assert actions.withdraw == (old,) and actions.send == (updated,)
    calls: list[dict[str, object]] = []

    def send(request: httpx.Request) -> httpx.Response:
        calls.append(json.loads(request.content)["params"]["arguments"])
        return receipt({"structuredContent": {"message_id": "new", "url": "/thread/1"}})

    guard.writable(tmp_path)
    with httpx.Client(transport=httpx.MockTransport(inbox.answering(send))) as http:
        delivery = Delivery(
            state=tmp_path,
            now=NOW,
            service=client.Inbox(opened=OPEN, cwd=tmp_path, http=http, until=math.inf),
            wake=lambda task: True,
            prepare=lambda wait: payload.message(
                wait, changed, "/repo", "https://board.test.invalid", payload.Material()
            ),
            saved=Record(entries=(old,)),
        )
        assert delivery.run(seen(updated), LIVE).problem is None
    assert len(calls) == 2
    assert calls[0]["supersedes"] == ["old"]
    assert "Check the tax change." in str(calls[1]["body"])


def test_a_question_lem_0_4_25_sent_for_a_read_on_a_moved_base_is_kept_after_the_update() -> (
    None
):
    # Criterion 4, step 4 of the plan of merge-question-gives-the-verdict-reason: the read of
    # Lem 0.4.25 holds the base sentence in `why` and no `verdict_why`.
    from lem.kernel.files import digest
    from unit.landing.verdict_reads import OldMergeRead

    found = merge_case()
    landing = found.look.record.landing
    assert landing
    moved = msgspec.structs.replace(
        landing.reads[0],
        base="c" * 40,
        base_tree="d" * 40,
        base_call="safe",
        why="The one commit that moved touches only the wake duties.",
    )
    kept = with_landing(found, msgspec.structs.replace(landing, reads=(moved,)))
    review = merges.review_of(kept)
    assert review is not None
    # The digest Lem 0.4.25 made of the same read, by its own struct.
    before = msgspec.json.decode(msgspec.json.encode(review), type=OldMergeRead)
    wait = source.wait_of(kept)
    assert wait is not None
    sent = msgspec.structs.replace(
        wait, review_digest=digest(msgspec.json.encode(before))
    )
    assert sent == wait
    actions = rules.decide(seen(wait), (sent_wait(sent),))
    assert (actions.withdraw, actions.send) == ((), ())


def test_new_proposal_clears_the_previous_merge_refusal() -> None:
    from lem.app.landing import propose_made

    record = merge_case().look.record
    landing = record.landing
    assert landing and landing.proposed and landing.pull
    refused = forge_refusal(landing.proposed.tip)
    before = msgspec.structs.replace(
        record, landing=msgspec.structs.replace(landing, refused=refused)
    )
    made = msgspec.structs.replace(landing.proposed, tip="c" * 40)
    updated = propose_made.opened(
        before, made=made, pull=landing.pull, approval=landing.standing
    )
    assert updated.landing and updated.landing.proposed == made
    assert updated.landing.refused is None


def test_stale_refusal_allows_a_question_and_current_refusal_explains_why() -> None:
    found = merge_case()
    landing = found.look.record.landing
    assert landing and landing.proposed
    stale = with_landing(
        found, msgspec.structs.replace(landing, refused=forge_refusal("c" * 40))
    )
    wait, _ = merge_poll(stale)
    assert wait.session == "first"
    assert "did not go through" not in note.merge_note(stale)
    refused = forge_refusal(landing.proposed.tip)
    current = with_landing(found, msgspec.structs.replace(landing, refused=refused))
    wait, _ = merge_poll(current)
    assert wait.session is None
    assert refused.line in note.merge_note(current)


def test_merge_polls_replace_the_tip_then_send_the_refusal_as_a_note() -> None:
    found = merge_case()
    original, _ = merge_poll(found)
    old = sent_wait(original)
    landing = found.look.record.landing
    assert landing and landing.proposed
    tip = "c" * 40
    next_landing = msgspec.structs.replace(
        landing,
        proposed=msgspec.structs.replace(landing.proposed, tip=tip),
        reads=(msgspec.structs.replace(landing.reads[0], tip=tip),),
    )
    updated, actions = merge_poll(with_landing(found, next_landing), (old,))
    assert updated.tip == tip and updated.session == old.wait.session
    assert actions.withdraw == (old,) and actions.send == (updated,)
    refused = forge_refusal(tip)
    stopped = with_landing(
        found, msgspec.structs.replace(next_landing, refused=refused)
    )
    replacement = sent_wait(updated)
    message, actions = merge_poll(stopped, (replacement,))
    assert actions.withdraw == (replacement,) and actions.send == (message,)
    assert message.session is None and not message.asks
    drafted = payload.message(
        message, stopped, "/repo", "https://board.test.invalid", payload.Material()
    )
    assert drafted.payload and refused.line in drafted.payload.body
    assert ":::question" not in drafted.payload.body


def test_a_conflict_replaces_the_merge_question_with_the_conflicts_note() -> None:
    # Criterion 8: GitHub shows the pull request conflicting, so the merge question goes and
    # the note says that the task's session resolves the conflict.
    found = merge_case()
    original, _ = merge_poll(found)
    old = sent_wait(original)
    conflicting = msgspec.structs.replace(
        found, row=msgspec.structs.replace(found.row, conflict=True)
    )
    note_wait, actions = merge_poll(conflicting, (old,))
    assert actions.withdraw == (old,) and actions.send == (note_wait,)
    assert note_wait.session is None and not note_wait.asks
    assert note_wait.review_digest is None
    words = payload.words_of(note_wait, conflicting, payload.Material())
    assert "conflicts with its base" in words
    assert "session resolves the conflict" in words
    assert ":::question" not in words


def test_poll_resumes_after_the_workspace_list_reads(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from lem.addons.inbox import schedule
    from lem.board import workspaces
    from lem.store.places import Workspace

    path = tmp_path / workspaces.WORKSPACES
    path.write_text("{")
    reports: list[tuple[str, str | None]] = []
    visited: list[Workspace] = []
    project = Workspace(
        checkout=tmp_path / "shop", lem=tmp_path / "lem", state=tmp_path / "state"
    )
    target = schedule.Target(
        where=project, url="https://board.test.invalid", host="studio"
    )

    def targets() -> tuple[schedule.Target, ...]:
        return tuple(target for _ in workspaces.listed(tmp_path))

    def tick(where: Workspace, now: Moment, url: str, *, local: Local) -> Record:
        visited.append(where)
        return Record()

    def report(name: str, why: str | None) -> None:
        reports.append((name, why))
        if why:
            path.write_text('["/scratch/shop"]')

    monkeypatch.setattr(schedule.workspace, "tick", tick)
    schedule.cycle(targets, report)
    schedule.cycle(targets, report)
    assert visited == [project]
    assert reports[0][0] == "*" and "no list of workspaces" in (reports[0][1] or "")
    assert reports[1:] == [("*", None), ("shop", None)]


def test_breaker_question_includes_the_document_for_the_current_hold(
    tmp_path: Path,
) -> None:
    from fakes.forge import LocalForge
    from fakes.git import ModelGit
    from fakes.ports import fake_ports
    from lem.addons.inbox.prepare import prepare as draft
    from lem.app.sessions.here import Here
    from lem.records.decisions import Breaker
    from lem.records.holds import BreakerHold
    from lem.store.places import Workspace

    state = tmp_path / ".lem" / "state"
    git = ModelGit(checkout=tmp_path)
    here = Here(
        where=Workspace(checkout=tmp_path, lem=state.parent, state=state),
        ports=fake_ports(git, LocalForge(remote=git)),
    )
    folder = here.folder("shop")
    folder.mkdir(parents=True)
    old = Breaker(
        id=1,
        at=NOW,
        cause="criteria",
        what="Prior decision",
        document="breaker-1.md",
        handoff="handoff.md",
    )
    current = msgspec.structs.replace(
        old, id=2, what="Confirm the export", document="breaker-2.md"
    )
    (folder / old.document).write_text("Old plan")
    document = folder / current.document
    document.write_text(
        "## Confirm the export\n\nThe warehouse will lose its pending orders.",
        encoding="utf-8",
    )
    found = fact("breaker")
    record = found.look.record
    task = msgspec.structs.replace(
        record.task,
        decisions=(old, current),
        hold=BreakerHold(number=current.id, since=NOW),
    )
    updated = with_record(found, msgspec.structs.replace(record, task=task))
    wait = source.wait_of(updated)
    assert wait and wait.session
    sent = draft(here, "https://board.test.invalid", (updated,), wait)
    assert (
        sent.payload
        and "The warehouse will lose its pending orders." in sent.payload.body
    )
    assert "Old plan" not in sent.payload.body
    assert all(choice in sent.payload.body for choice in ("Help", "Park", "Drop"))
    document.write_bytes(b"\xff")
    fallback = draft(here, "https://board.test.invalid", (updated,), wait)
    assert fallback.payload and "Confirm the export" in fallback.payload.body


def thread_reply(*messages: tuple[str, str], thread: str = "t1") -> httpx.Response:
    """A read of a thread that holds `messages`, each an id and its author's kind."""
    listed = [{"id": one, "author": {"kind": kind}} for one, kind in messages]
    return receipt(
        {"structuredContent": {"thread": {"thread_id": thread, "messages": listed}}}
    )


def delivery_of(
    tmp_path: Path,
    http: httpx.Client,
    saved: Record,
    wakes: list[str],
    until: float = math.inf,
) -> Delivery:
    """The look's delivery over `http`, waking each task it names into `wakes`."""
    state = tmp_path / "state"
    guard.writable(state)

    def wake(task: str) -> bool:
        wakes.append(task)
        return True

    return Delivery(
        state=state,
        now=LATER,
        service=client.Inbox(opened=OPEN, cwd=tmp_path, http=http, until=until),
        wake=wake,
        prepare=prepare,
        saved=saved,
    )


def test_his_reply_to_a_gone_session_wakes_the_live_one_before_the_question_is_replaced(
    tmp_path: Path,
) -> None:
    """Session A asked; A ended; he replied to A's question. With no live session the
    question stays; when B runs, the look reads the reply before it replaces the question
    and wakes B once; when B stops before it acts, C is woken once more."""
    asked = Entry(
        wait=WAIT, key="k", sent=Sent(message_id="msg_1", thread_id="t1", url="/t1")
    )
    calls: list[str] = []

    def request(sent: httpx.Request) -> httpx.Response:
        call = json.loads(sent.content)["params"]
        calls.append(call["name"])
        if call["name"] == "read_thread":
            return thread_reply(("msg_1", "agent"), ("reply", "person"))
        message = f"msg_{len(calls)}"
        return receipt({"structuredContent": {"message_id": message, "url": "/t1"}})

    wakes: list[str] = []
    with httpx.Client(transport=httpx.MockTransport(inbox.answering(request))) as http:
        looked = delivery_of(tmp_path, http, Record(entries=(asked,)), wakes)
        alone = looked.run(seen(behind=frozenset((WAIT.key,))), {})
        assert alone.entries == (asked,) and calls == [] and wakes == []
        # The wait stands and names no session: no live session can take a reply yet.
        nobody = msgspec.structs.replace(WAIT, session=None)
        kept = looked.run(seen(nobody), {})
        assert kept.entries == (asked,) and calls == [] and wakes == []
        second = msgspec.structs.replace(WAIT, session="second")
        replaced = looked.run(seen(second), {"shop": "second"})
        assert calls[0] == "read_thread" and wakes == ["shop"]
        (new,) = replaced.entries
        assert (new.wait, new.woke, new.woke_to) == (second, ("reply",), "second")
        third = msgspec.structs.replace(WAIT, session="third")
        again = looked.run(seen(third), {"shop": "third"})
        assert wakes == ["shop", "shop"]
        assert again.entries[0].woke_to == "third"
        looked.run(seen(third), {"shop": "third"})
        assert wakes == ["shop", "shop"]


def test_a_look_past_its_time_names_what_it_did_not_reach_and_makes_it_first(
    tmp_path: Path,
) -> None:
    from lem.addons.inbox import effects

    other = msgspec.structs.replace(WAIT, key="breaker:shop:2")
    sent: list[str] = []

    def request(request: httpx.Request) -> httpx.Response:
        key = json.loads(request.content)["params"]["arguments"]["subject"]
        sent.append(key)
        return receipt({"structuredContent": {"message_id": key, "url": "/t1"}})

    wakes: list[str] = []
    with httpx.Client(transport=httpx.MockTransport(inbox.answering(request))) as http:
        late = delivery_of(tmp_path, http, Record(), wakes, until=0.0)
        missed = late.run(seen(WAIT, other), LIVE)
        assert sent == [] and missed.problem == effects.LATE
        assert missed.unreached == (WAIT.key, other.key)
        ordered = Record(unreached=(other.key,))
        first = delivery_of(tmp_path, http, ordered, wakes)
        done = first.run(seen(WAIT, other), LIVE)
    assert [one.wait.key for one in done.entries] == [other.key, WAIT.key]
    assert done.unreached == ()


def test_one_refusal_is_one_problem_line_however_many_sends_it_stopped(
    tmp_path: Path,
) -> None:
    others = tuple(
        msgspec.structs.replace(WAIT, key=f"breaker:shop:{index}") for index in range(3)
    )
    wakes: list[str] = []
    with httpx.Client(
        transport=httpx.MockTransport(lambda request: httpx.Response(500))
    ) as http:
        done = delivery_of(tmp_path, http, Record(), wakes).run(seen(*others), LIVE)
    assert done.problem == "the owner's Inbox did not answer: HTTPStatusError"


def test_a_wait_whose_moment_is_after_the_looks_goes_at_once() -> None:
    from datetime import timedelta

    ahead = msgspec.structs.replace(WAIT, since=NOW + timedelta(hours=2))
    assert rules.decide(seen(ahead, now=NOW), ()).send == (ahead,)


def test_a_send_goes_only_to_a_port_whose_tools_are_the_inboxs(tmp_path: Path) -> None:
    posted: list[str] = []

    def other(request: httpx.Request) -> httpx.Response:
        found = json.loads(request.content)
        posted.append(found.get("method", ""))
        if found["method"] == "tools/list":
            return httpx.Response(200, json={"jsonrpc": "2.0", "id": 1, "result": {}})
        return pytest.fail("A service that is not the Inbox gets no task's words")

    pending = prepare(WAIT).payload
    assert pending is not None
    with httpx.Client(transport=httpx.MockTransport(other)) as http:
        service = client.Inbox(opened=OPEN, cwd=tmp_path, http=http, until=math.inf)
        with pytest.raises(Refusal) as refused:
            service.send(pending, WAIT.session)
    assert "not the Inbox" in refused.value.why
    assert posted == ["tools/list"]


def test_a_late_home_value_reaches_the_inbox_merge_question_with_its_words(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A task proposed while the agent merged, its read says merge; then the developer's home
    file says `land = "owner"`: the Inbox's tick passes on a merge that is his, and its
    question says so in the words of his own settings, as the board does."""
    from lem.addons.inbox import workspace as inbox_workspace
    from lem.model.landing import merge
    from lem.model.owner import waiting
    from lem.store import tasks
    from unit.landing.merges import opened
    from unit.task.spaces import SETTINGS, workspace

    where = workspace(tmp_path / "repo", SETTINGS + 'land = "agent"\n')
    tasks.create(where.state, opened())
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    handed: list[looking.Looked] = []

    def reconciled(_called: object, seen: looking.Looked, *_: object) -> Record:
        handed.append(seen)
        return Record()

    monkeypatch.setattr(inbox_workspace.reconcile, "looked", reconciled)
    link = "https://board.test.invalid"
    assert inbox_workspace.tick(where, NOW, link, local=LOCAL) == Record()
    assert handed == []
    (tmp_path / "config" / "lem").mkdir(parents=True)
    (tmp_path / "config" / "lem" / "settings.toml").write_text(
        '[branch]\nland = "owner"\n'
    )
    inbox_workspace.tick(where, NOW, link, local=LOCAL)
    [seen] = handed
    rows = waiting.rows(seen.looks, now=NOW)
    [row] = [one for one in source.eligible_rows(rows) if one.kind == "merge"]
    found = source.RowFacts(row=row, look=seen.looks[0], claude=None, now=NOW)
    question, said = body.merge(found)
    assert question.startswith(f"Merge {found.look.record.task.slug} at commit ")
    assert merge.LAND_OWN in said


def test_an_idle_inbox_reads_no_merge_settings_so_a_damaged_local_file_stops_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With no open task, the Inbox's look reads no merge settings (`merge_look.bases_of`), so a
    damaged `.lem/settings.local.toml` stops neither the look nor the tick."""
    from lem.addons.inbox import workspace as inbox_workspace
    from unit.task.spaces import workspace

    where = workspace(tmp_path / "repo")
    (where.checkout / ".lem" / "settings.local.toml").write_text("[branch\n")
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    link = "https://board.test.invalid"
    assert inbox_workspace.tick(where, NOW, link, local=LOCAL) == Record()


def test_criterion_1_the_interview_makes_no_message_and_an_old_one_is_kept(
    tmp_path: Path,
) -> None:
    """The release before sent one message for the interview of report-dates, which began at
    10:00. Its fourth question ended the session's turn at 10:34: at 10:20 and at 10:36 the
    interview's row makes no wait of the server's, and the look keeps the old message, marks it
    kept, and sends no other."""
    from datetime import timedelta

    from lem.addons.inbox import snapshot
    from lem.app.owner import forge, looking

    began = records.MOMENT
    hold = OwnerHold(
        on="interview", line="the interview waits for the owner", since=began
    )
    record = records.record("report-dates", status="shaping", hold=hold)
    live = {"report-dates": "first"}

    def looked_at(ended: Moment | None, now: Moment) -> tuple[Row, Look]:
        session = Session(live=True, since=began, ended=ended)
        looked = looking.Looked(
            looks=(TaskLook(record=record, session=session),), forge=forge.Look()
        )
        facts = source.facts(looked, live, now, tmp_path.joinpath)
        (found,) = facts
        assert source.wait_of(found) is None
        with pytest.MonkeyPatch.context() as patched:
            patched.setattr(snapshot.door, "status", lambda: OPEN)
            look = snapshot.look_of(facts, looked, now, frozenset(), paged=frozenset())
        return found.row, look

    first_row, first = looked_at(None, began + timedelta(minutes=20))
    later_row, later = looked_at(
        began + timedelta(minutes=34), began + timedelta(minutes=36)
    )
    assert (first_row.asked, later_row.asked) == (None, began + timedelta(minutes=34))
    assert first.waits == later.waits == ()
    assert later.shaped == {("held:report-dates", began)}
    old = Wait(
        key="held:report-dates",
        task="report-dates",
        kind="held",
        since=began,
        asks=True,
        session="first",
    )
    entry = Entry(wait=old, key="sent-key", sent=Sent(message_id="m1", thread_id="t1"))
    assert rules.decide(later, (entry,)) == rules.Actions()
    marked = msgspec.structs.replace(entry, kept=True)
    assert rules.decide(later, (marked,)) == rules.Actions()


def test_a_kept_old_note_goes_only_once_a_session_read_it_or_its_task_ended() -> None:
    """A note of the release before for the interview stays while no session of its task read
    it, whatever its row does; once read, or once its task ended, it is withdrawn while the
    Inbox runs, and a note that went with no session, which holds no question, is forgotten."""
    old = Wait(
        key="held:shop", task="shop", kind="held", since=NOW, asks=True, session="a"
    )
    entry = Entry(
        wait=old, key="k", sent=Sent(message_id="m1", thread_id="t1"), kept=True
    )
    open_task = frozenset(("shop",))
    assert rules.decide(seen(tasks=open_task), (entry,)) == rules.Actions()
    read = frozenset(("m1",))
    assert rules.decide(seen(read=read), (entry,)).withdraw == (entry,)
    assert rules.decide(seen(read=read, opened=STOPPED), (entry,)) == rules.Actions()
    assert rules.decide(seen(tasks=frozenset()), (entry,)).withdraw == (entry,)
    note = msgspec.structs.replace(
        entry, wait=msgspec.structs.replace(old, session=None, asks=False)
    )
    assert rules.decide(seen(read=read, opened=STOPPED), (note,)).forget == (note,)


# Criterion 5 of `docs/plans/2026-12-07-change-ask-five-gaps.md`: the lead's planned task `site`,
# its plan held for the owner's read, and its lead's live session.
SITE = "site"
LEAD = {SITE: "lead"}
SITE_LINK = "https://board.test.invalid"


class Planned:
    """The workspace of `site`, its board look, and the owner's Inbox, which answers each send
    with the next message id; a send whose key `took` names gets that first message again, as
    the Inbox answers a send it took once, and a send while `lost` is set loses its reply."""

    def __init__(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        from fakes.forge import LocalForge
        from fakes.git import ModelGit
        from fakes.ports import fake_ports
        from lem.addons.inbox import snapshot
        from lem.app.owner import forge, looking
        from lem.app.sessions.here import Here
        from lem.store.places import Workspace

        state = tmp_path / ".lem" / "state"
        git = ModelGit(checkout=tmp_path)
        self.called = Here(
            where=Workspace(checkout=tmp_path, lem=state.parent, state=state),
            ports=fake_ports(git, LocalForge(remote=git)),
        )
        guard.writable(state)
        self.called.folder(SITE).mkdir(parents=True)
        record = records.record(
            SITE,
            status="planned",
            hold=OwnerHold(on="plan", line="the owner reads the plan", since=NOW),
        )
        session = Session(live=True, since=NOW)
        self.looked = looking.Looked(
            looks=(TaskLook(record=record, session=session),), forge=forge.Look()
        )
        monkeypatch.setattr(snapshot, "live_of", lambda here, seen: LEAD)
        monkeypatch.setattr(snapshot.door, "status", lambda: OPEN)
        self.calls: list[dict[str, object]] = []
        self.took: dict[str, str] = {}
        self.lost = False

    def answer(self, request: httpx.Request) -> httpx.Response:
        arguments = json.loads(request.content)["params"]["arguments"]
        self.calls.append(arguments)
        if self.lost:
            raise httpx.ReadTimeout("test")
        key = str(arguments["idempotency_key"])
        message = self.took.setdefault(key, f"msg_{len(self.calls)}")
        return receipt({"structuredContent": {"message_id": message, "url": "/t/1"}})

    def view(self, summary: str) -> Snapshot:
        """The board's look at `site` after the lead's summary became `summary`."""
        from lem.addons.inbox import snapshot

        folder = self.called.folder(SITE)
        (folder / "plan-summary.md").write_text(summary, encoding="utf-8")
        return snapshot.gather(self.called, self.looked, LATER)

    def run(self, summary: str, saved: Record | None = None) -> Record:
        """One look of the board's server at `site` with the summary `summary`."""
        from lem.addons.inbox.prepare import prepare as prepared

        found = self.view(summary)
        state = self.called.where.state
        handler = inbox.answering(self.answer)
        with httpx.Client(transport=httpx.MockTransport(handler)) as http:
            delivery = Delivery(
                state=state,
                now=LATER,
                service=client.Inbox(opened=OPEN, cwd=state, http=http, until=math.inf),
                wake=lambda task: True,
                prepare=lambda wait: prepared(
                    self.called, SITE_LINK, found.facts, wait
                ),
                saved=store.read(state) if saved is None else saved,
            )
            return delivery.run(found.look, LEAD)

    def sends(self) -> list[dict[str, object]]:
        """The messages sent, each withdrawal apart."""
        return [call for call in self.calls if not call.get("supersedes")]


def test_criterion_5_a_second_summary_of_a_plan_that_waits_replaces_the_message_he_reads(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    planned = Planned(tmp_path, monkeypatch)
    first = planned.run("Summary A: the export in 2 tasks.\n")
    assert len(planned.calls) == 1
    assert "Summary A" in str(planned.calls[0]["body"])
    assert first.entries[0].sent is not None
    replaced = planned.run("Summary B: the export in 3 tasks.\n")
    assert len(planned.calls) == 3
    withdrawal, message = planned.calls[1:]
    assert withdrawal["supersedes"] == ["msg_1"]
    assert "Summary B" in str(message["body"])
    assert "Summary A" not in str(message["body"])
    (entry,) = replaced.entries
    assert entry.sent is not None and entry.sent.message_id == "msg_3"
    # The same summary again sends nothing.
    assert planned.run("Summary B: the export in 3 tasks.\n") == replaced
    assert len(planned.calls) == 3


def test_criterion_5_a_plan_message_of_the_release_before_is_replaced_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An entry the release before saved has no digest of the summary: the first look after the
    update replaces its message once, with the same summary, and the next look keeps the new
    one; the entry the new code writes holds each key of the old form."""
    planned = Planned(tmp_path, monkeypatch)
    wait = {
        "key": f"plan:{SITE}",
        "task": SITE,
        "kind": "plan",
        "since": msgspec.to_builtins(NOW),
        "asks": True,
        "session": "lead",
    }
    entry = {
        "wait": wait,
        "key": f"lem-plan:{SITE}-0a1b2c3d4e5f",
        "sent": {"message_id": "msg_old", "thread_id": "t1", "url": "/t/1"},
    }
    raw = msgspec.json.encode({"entries": [entry]})
    old = msgspec.json.decode(raw, type=Record)
    summary = "Summary A: the export in 2 tasks.\n"
    replaced = planned.run(summary, saved=old)
    assert [call.get("supersedes") for call in planned.calls] == [["msg_old"], None]
    assert "Summary A" in str(planned.calls[1]["body"])
    assert planned.run(summary) == replaced
    assert len(planned.calls) == 2
    written = json.loads((planned.called.where.state / store.RECORD).read_bytes())
    (kept,) = written["entries"]
    assert set(entry) <= set(kept)
    assert set(wait) <= set(kept["wait"])


def test_criterion_5_the_saved_digest_is_of_the_summary_the_message_carried(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The look read summary A, and the file became B before the message read it: the entry
    names B, which its message carried, so the next look, which reads A, replaces it."""
    from lem.addons.inbox.prepare import prepare as prepared

    planned = Planned(tmp_path, monkeypatch)
    looked_at = planned.view("Summary A: the export in 2 tasks.\n")
    (wait,) = looked_at.look.waits
    folder = planned.called.folder(SITE)
    (folder / "plan-summary.md").write_text(
        "Summary B: in 3 tasks.\n", encoding="utf-8"
    )
    entry = prepared(planned.called, SITE_LINK, looked_at.facts, wait)
    assert entry.payload is not None and "Summary B" in entry.payload.body
    later = planned.view("Summary B: in 3 tasks.\n")
    assert entry.wait == later.look.waits[0] != wait
    sent = msgspec.structs.replace(
        entry, payload=None, sent=Sent(message_id="msg_1", url="/t/1")
    )
    actions = rules.decide(seen(wait), (sent,))
    assert actions.withdraw == (sent,) and actions.send == (wait,)


def test_criterion_5_a_plan_message_whose_receipt_was_lost_is_withdrawn_before_the_new_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The Inbox took the message with summary A, its reply was lost, and the summary became B:
    the look sends A again with its key, which gives the first message, withdraws that message
    and sends B. A send again that fails keeps the entry for the next look."""
    planned = Planned(tmp_path, monkeypatch)
    planned.lost = True
    pending = planned.run("Summary A: the export in 2 tasks.\n")
    (entry,) = pending.entries
    assert entry.sent is None and entry.payload is not None
    first = entry.payload.idempotency_key
    planned.took[first] = "msg_first"
    retried = planned.run("Summary B: the export in 3 tasks.\n")
    assert retried.entries == (entry,) and retried.problem
    assert len(planned.calls) == 2
    assert planned.calls[1]["idempotency_key"] == first
    planned.lost = False
    replaced = planned.run("Summary B: the export in 3 tasks.\n")
    again, withdrawal, message = planned.calls[2:]
    assert again["idempotency_key"] == first
    assert "Summary A" in str(again["body"])
    assert withdrawal["supersedes"] == ["msg_first"]
    assert "Summary B" in str(message["body"])
    (kept,) = replaced.entries
    assert kept.sent is not None and kept.sent.message_id == "msg_5"
    assert replaced.problem is None


def test_a_pending_plan_entry_waits_for_the_door_and_a_pending_merge_entry_is_forgotten(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    planned = Planned(tmp_path, monkeypatch)
    (before,) = planned.view("Summary A: the export in 2 tasks.\n").look.waits
    (after,) = planned.view("Summary B: the export in 3 tasks.\n").look.waits
    entry = prepare(before)
    recovered = rules.decide(seen(after), (entry,))
    assert recovered.recover == (entry,) and recovered.send == (after,)
    assert not recovered.forget and not recovered.retry
    assert rules.decide(seen(after, opened=STOPPED), (entry,)) == rules.Actions()
    found = merge_case()
    original, _ = merge_poll(found)
    landing = found.look.record.landing
    assert landing
    review = msgspec.structs.replace(landing.reads[0], why="Check the tax change.")
    changed = with_landing(found, msgspec.structs.replace(landing, reads=(review,)))
    updated = source.wait_of(changed)
    assert updated is not None and updated != original
    merge_entry = prepare(original)
    actions = rules.decide(seen(updated), (merge_entry,))
    assert actions.forget == (merge_entry,) and actions.send == (updated,)
    assert not actions.recover
