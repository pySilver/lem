"""The criteria that wait for the owner's yes, in the task's Inbox thread (criterion 2 of
`docs/plans/2026-12-04-questions-on-plannotator.md`, and "A wait from the release before"): the
session's criteria's ask is the one message, and the server sends none of its own; a note of the
release before for the criteria stays in the Inbox until a session of the task read it, `lem ask
show` lists it with the owner's replies and the question it names by its copy
(`inbox/QID/criteria.md`), the session takes his typed "Yes" there, and only then does the server
withdraw it; the server's record of the release before reads, and keeps each old key; `lem task
show` names the criteria's question while it waits."""

import json
import math
from datetime import timedelta
from functools import partial
from typing import TYPE_CHECKING

import httpx
import msgspec
import pytest

from fakes import inbox
from fakes.command import lem
from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.plannotator import FakePlannotator
from fakes.ports import fake_ports
from lem.addons.inbox import asks, client, old, snapshot, source, store
from lem.addons.inbox.delivery import Delivery
from lem.addons.inbox.messages import Door
from lem.app.asks import criteria_put, old_notes
from lem.app.criteria import answer_yes, approve, typed
from lem.app.decisions.writing import updated
from lem.app.owner import forge, looking
from lem.app.sessions.here import Here
from lem.kernel import clock
from lem.model.asks import inbox_walk
from lem.model.criteria import digest
from lem.model.criteria.unblocked import unblocked
from lem.model.owner import hold_question, waiting
from lem.model.owner.looks import Look as TaskLook
from lem.model.owner.looks import Session
from lem.ports.plannotator_inbox import Message
from lem.records.criteria import Criteria
from lem.records.grilling import Grill, Grilling, Obstacle
from lem.records.holds import OwnerHold
from lem.store import places
from unit.asks import world
from unit.criteria import world as criteria_world
from unit.criteria.world import FULL
from unit.task.spaces import result

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.records import Record
    from lem.ports.plannotator_inbox import Sent
    from lem.records.record import Record as TaskRecord
    from lem.records.task import Task

# Each ask here goes to the task's Inbox thread: its wait is no talk (`world.inbox_task`, or the
# criteria of a request somebody else wrote under "busy").

OPEN = Door(running=True, url="http://127.0.0.1:19080", why="no tailnet address")
# The Claude Code id of the session that the release before's note went as, now gone.
GONE = "00000000-1111-4222-8333-444444444444"
LIVE = Session(live=True, since=world.EARLY)


@pytest.fixture(autouse=True)
def own_home(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Point Lem's home folder into the case's own folder: the owner's "busy" that a case says
    reaches no other case."""
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    return world.workspace(tmp_path / "shop")


@pytest.fixture
def fake() -> FakePlannotator:
    return FakePlannotator(session=world.SESSION)


def here_of(checkout: Path) -> Here:
    """The workspace of `checkout` as the board server binds it."""
    state = checkout / places.STATE
    git = ModelGit(checkout=checkout)
    return Here(
        where=places.Workspace(checkout=checkout, lem=state.parent, state=state),
        ports=fake_ports(git, LocalForge(remote=git)),
    )


def no_call(request: httpx.Request) -> httpx.Response:
    return pytest.fail(f"The look makes no call here: {request.content!r}")


def server_look(
    checkout: Path,
    session: Session | None,
    monkeypatch: pytest.MonkeyPatch,
    transport: httpx.MockTransport | None = None,
) -> Record:
    """One look of the board server at the workspace, its task's session as `session` says,
    with the old notes of its tasks named in their folders after it."""
    called = here_of(checkout)
    look = TaskLook(record=world.read(checkout), session=session)
    seen = looking.Looked(looks=(look,), forge=forge.Look())
    now = world.EARLY + timedelta(minutes=5)
    monkeypatch.setattr(snapshot.door, "status", lambda: OPEN)
    view = snapshot.gather(called, seen, now)
    state = checkout / places.STATE
    with httpx.Client(transport=transport or httpx.MockTransport(no_call)) as http:
        delivery = Delivery(
            state=state,
            now=now,
            service=client.Inbox(opened=OPEN, cwd=checkout, http=http, until=math.inf),
            wake=lambda task: pytest.fail(f"No session of {task} runs to wake"),
            prepare=lambda wait: pytest.fail(f"No row of the case sends: {wait}"),
            saved=store.read(state),
            asks=partial(
                asks.acted, port=FakePlannotator(), looks=seen.looks, live=view.live
            ),
        )
        record = delivery.run(view.look, view.live)
    old.published(called, seen, record)
    return record


def old_note(checkout: Path, fake: FakePlannotator) -> Sent:
    """The criteria of the task wait for the owner's yes, and the release before sent its note
    for them as the session that is now gone, with the copy of the criteria attached at
    `inbox/QID/criteria.md`: the note's receipt."""
    world.criteria_task(checkout, FULL)
    task = world.read(checkout).task
    qid = hold_question.asked_id(task)
    assert qid is not None
    copy = world.folder_of(checkout) / "inbox" / qid / "criteria.md"
    copy.parent.mkdir(parents=True)
    copy.write_text(unblocked(FULL), encoding="utf-8")
    fake.session = GONE
    sent = fake.send(
        Message(
            thread=world.SLUG,
            body=f":::question-text\nApprove the criteria of {world.SLUG}?\n\n:::",
            attachments=(str(copy),),
            idempotency_key=f"lem-held:{world.SLUG}-0a1b2c3d4e5f",
        )
    )
    fake.session = world.SESSION
    return sent


def before_form(checkout: Path, sent: Sent, since: str) -> dict[str, object]:
    """The record of the server's Inbox as the release before wrote it, with its note of the
    criteria: the note's entry as written."""
    entry: dict[str, object] = {
        "wait": {
            "key": f"held:{world.SLUG}",
            "task": world.SLUG,
            "kind": "criteria",
            "since": since,
            "asks": True,
            "session": GONE,
        },
        "key": f"lem-held:{world.SLUG}-0a1b2c3d4e5f",
        "sent": {
            "message_id": sent.message_id,
            "thread_id": sent.thread_id,
            "url": sent.url,
        },
        "woke": ["msg_0"],
        "woke_to": "an-older-session",
    }
    written = {
        "door": {"running": True, "url": "http://127.0.0.1:19080"},
        "entries": [entry],
        "looked": "2026-01-01T09:01:00Z",
    }
    state = checkout / places.STATE
    (state / store.RECORD).write_bytes(json.dumps(written).encode())
    return entry


def since_of(task: Task) -> str:
    hold = task.hold
    assert isinstance(hold, OwnerHold)
    return hold.since.strftime("%Y-%m-%dT%H:%M:%SZ")


def test_criterion_2_the_criteria_reach_the_inbox_as_the_ask_and_not_as_the_servers_note(
    checkout: Path, fake: FakePlannotator, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The criteria wait for his yes and the session asked them as its ask: the thread holds
    that one message, whole, with one question; the server's look makes no wait for the
    criteria's hold and sends nothing."""
    world.inbox_criteria_task(checkout, FULL)
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    seen = looking.Looked(
        looks=(TaskLook(record=world.read(checkout), session=LIVE),), forge=forge.Look()
    )
    rows = waiting.rows(seen.looks, now=world.EARLY)
    assert [row.kind for row in rows] == ["criteria"]
    folder = partial(places.task_folder, checkout / places.STATE)
    facts = source.facts(seen, {world.SLUG: world.SESSION}, world.EARLY, folder)
    assert [source.wait_of(found) for found in facts] == [None]
    record = server_look(checkout, LIVE, monkeypatch)
    assert record.entries == ()
    (only,) = [message for _, message in fake.messages]
    assert only.idempotency_key == world.ask_of(checkout).idempotency_key
    for line in FULL.strip().split("\n"):
        assert line in only.body
    assert only.body.count(":::question") == 1


# What an agent of the grilling wrote, with a line that would open a block of the Inbox.
MEANS = "An order with no note writes the word None today."
AGENTS_LINE = ":::note"


def grilled_task(checkout: Path) -> None:
    """The task whose criteria `FULL` wait for his yes, grilled by two agents: one named an
    obstacle and a guess, the other failed with the line `AGENTS_LINE` in why."""
    obstacle = Obstacle(criteria=(2,), place="src/export/rows.py:88", means=MEANS)
    grills = (
        Grill(
            number=1,
            name="fable",
            seat="claude/fable:high",
            agent="claude",
            started=world.EARLY,
            ended=world.EARLY,
            obstacles=(obstacle,),
            view=("A writer beside write_row.",),
        ),
        Grill(
            number=2,
            name="astra",
            seat="codex/gpt-6.2-astra:high",
            agent="codex",
            started=world.EARLY,
            ended=world.EARLY,
            failed=f"did not end within 8 minutes\n{AGENTS_LINE}",
        ),
    )
    grilling = Grilling(started=world.EARLY, digest="x", criteria=2, grills=grills)
    world.inbox_criteria_task(checkout, FULL, criteria=Criteria(grilling=grilling))


def test_the_grilling_stands_after_the_criteria_as_markdown_under_lems_lines(
    checkout: Path, fake: FakePlannotator
) -> None:
    """The body the criteria's ask sends: the question first, then the criteria, then their
    grilling as Markdown in no fence in the closed fold "What the code check found", Lem's lines
    first, and the agent's line `:::note` as `\\:::note`, which opens no block of the Inbox; the
    question is the one block."""
    grilled_task(checkout)
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    ((_, message),) = fake.messages
    body = message.body
    criteria = unblocked(FULL).rstrip("\n")
    assert f"{criteria}\n\n" in body
    assert body.index(f"Approve the criteria of {world.SLUG}?") < body.index(criteria)
    _, _, after = body.partition(criteria + "\n\n")
    head = "<details>\n<summary>What the code check found</summary>\n\n"
    assert after.startswith(head)
    grilling = after.removeprefix(head).removesuffix("\n\n</details>\n")
    assert grilling.split("\n\n") == [
        "Fable (1) read the criteria against the code: 1 obstacle.",
        "Astra (2) failed; why is in the block below.",
        (
            "These obstacles are of the criteria before the change: nobody grilled the "
            "new text."
        ),
        "Fable (1), claude/fable:high",
        (
            f"- Criterion 2, at `src/export/rows.py:88`: {MEANS}\n"
            "- Guess: A writer beside write_row."
        ),
        "Astra (2), codex/gpt-6.2-astra:high",
        f"- Failed: did not end within 8 minutes\n\\{AGENTS_LINE}",
    ]
    assert "```" not in body
    assert AGENTS_LINE not in body.replace(f"\\{AGENTS_LINE}", "")
    opened = [part.head for part in inbox_walk.parts(body) if part.kind != "fence"]
    assert opened == [":::question"]


def test_an_old_criteria_note_is_kept_until_a_session_read_it_and_its_typed_yes_is_taken(
    checkout: Path, fake: FakePlannotator, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The release before sent its note for the criteria; the session it went as stopped, and
    the owner replied "Yes" there. The server keeps the note at each look, with no live session
    to wake. The next session's `lem ask show` lists it with his reply, the question its copy
    names and the mark of the criteria it showed; the session takes his typed "Yes" with that
    question, which approves the criteria; then the server withdraws the note."""
    sent = old_note(checkout, fake)
    yes = fake.owner_reply(sent.thread_id, "Yes", sent.message_id)
    before_form(checkout, sent, since_of(world.read(checkout).task))
    for _ in range(2):
        record = server_look(checkout, None, monkeypatch)
        (entry,) = record.entries
        assert entry.kept and entry.sent is not None
    folder = world.folder_of(checkout)
    (note,) = old_notes.kept_of(folder)
    assert (note.message_id, note.kind) == (sent.message_id, "criteria")
    shown = world.show_asks(checkout, fake)
    (listed,) = shown.old
    qid = hold_question.asked_id(world.read(checkout).task)
    assert listed.question == f"criterion:{world.SLUG}:{qid}"
    assert listed.copy == f"inbox/{qid}/criteria.md"
    assert listed.shown == digest.shown(FULL.encode())
    assert [(one.id, one.body) for one in listed.replies] == [(yes, "Yes")]
    assert [wait.kind for wait in shown.waits] == ["criteria"]
    assert old_notes.read_of(folder) == {sent.message_id}
    asked = approve.Asked(by="owner", shown=listed.shown)
    taken = answer_yes.taken(
        checkout, world.SLUG, asked, (listed.question, "inbox"), fake
    )
    assert taken.recorded
    assert [one.number for one in world.read(checkout).task.criteria.approvals] == [1]
    withdrawn: list[dict[str, object]] = []

    def answered(request: httpx.Request) -> httpx.Response:
        call = json.loads(request.content)["params"]
        withdrawn.append(call["arguments"])
        reply = {"structuredContent": {"message_id": "msg_w", "url": "/t"}}
        return httpx.Response(200, json={"jsonrpc": "2.0", "id": 1, "result": reply})

    transport = httpx.MockTransport(inbox.answering(answered))
    done = server_look(checkout, LIVE, monkeypatch, transport)
    assert done.entries == ()
    (call,) = withdrawn
    assert call["supersedes"] == [sent.message_id]
    assert call["agent_session"] == GONE
    assert old_notes.kept_of(folder) == ()
    assert not (folder / "inbox" / "read.json").exists()


def test_an_old_note_whose_criteria_changed_gives_no_mark_to_approve(
    checkout: Path, fake: FakePlannotator, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The criteria changed after the note of the release before: `lem ask show` lists the
    note with its question and no mark, so his "Yes" there approves no other text."""
    sent = old_note(checkout, fake)
    before_form(checkout, sent, since_of(world.read(checkout).task))
    server_look(checkout, None, monkeypatch)
    sheet = world.folder_of(checkout) / "criteria.md"
    sheet.write_text(FULL + "\n2. A second criterion.\n", encoding="utf-8")
    (listed,) = world.show_asks(checkout, fake).old
    assert listed.question is not None and listed.shown is None


def test_the_servers_record_of_the_release_before_reads_and_keeps_each_old_key(
    checkout: Path, fake: FakePlannotator, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`inbox.json` as the release before wrote it reads; the record the new code writes holds
    each old key with its value, `kept` beside them, and still reads as the release before
    read it."""
    sent = old_note(checkout, fake)
    old_entry = before_form(checkout, sent, since_of(world.read(checkout).task))
    server_look(checkout, None, monkeypatch)
    state = checkout / places.STATE
    after = json.loads((state / store.RECORD).read_bytes())
    (new_entry,) = after["entries"]
    for key, value in old_entry.items():
        assert new_entry[key] == value, key
    assert new_entry["kept"] is True

    class BeforeEntry(msgspec.Struct, kw_only=True):
        wait: dict[str, object]
        key: str
        sent: dict[str, object] | None = None
        woke: tuple[str, ...] = ()
        woke_to: str | None = None

    class BeforeRecord(msgspec.Struct, kw_only=True):
        entries: tuple[BeforeEntry, ...] = ()

    read = msgspec.json.decode((state / store.RECORD).read_bytes(), type=BeforeRecord)
    assert read.entries[0].key == old_entry["key"]


def test_an_old_note_of_a_task_that_ended_is_withdrawn_unread(
    checkout: Path, fake: FakePlannotator, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The task of an old note was dropped before any session read it: no session of it reads
    the note, so the server withdraws it."""
    sent = old_note(checkout, fake)
    before_form(checkout, sent, since_of(world.read(checkout).task))
    server_look(checkout, None, monkeypatch)

    def dropped(record: TaskRecord) -> TaskRecord:
        task = msgspec.structs.replace(record.task, status="dropped", hold=None)
        return msgspec.structs.replace(record, task=task)

    updated(checkout / places.STATE, world.SLUG, dropped)
    calls: list[str] = []

    def answered(request: httpx.Request) -> httpx.Response:
        calls.append(json.loads(request.content)["params"]["name"])
        reply = {"structuredContent": {"message_id": "msg_w", "url": "/t"}}
        return httpx.Response(200, json={"jsonrpc": "2.0", "id": 1, "result": reply})

    transport = httpx.MockTransport(inbox.answering(answered))
    assert server_look(checkout, None, monkeypatch, transport).entries == ()
    assert calls == ["send_message"]


def test_lem_task_show_names_the_criteria_question_while_it_waits(
    tmp_path: Path,
) -> None:
    checkout = criteria_world.workspace(tmp_path / "shop")
    criteria_world.task(checkout, hold=criteria_world.WAITS)
    sheet = criteria_world.sheet(checkout, criteria_world.FULL)
    before = result(lem("task", "show", criteria_world.SLUG, cwd=checkout))
    assert before["criteria_question"] == clock.compact(criteria_world.EARLY)
    typed.typed(checkout, criteria_world.SLUG, "why two columns?")
    asked = result(lem("task", "show", criteria_world.SLUG, cwd=checkout))
    assert asked["criteria_question"] == clock.compact(criteria_world.EARLY)
    again = typed.unchanged(checkout, criteria_world.SLUG)
    renewed = result(lem("task", "show", criteria_world.SLUG, cwd=checkout))
    qid = criteria_world.read(checkout).task.questions[-1].id.rpartition(":")[2]
    assert renewed["criteria_question"] == qid
    assert renewed["criteria_question"] != asked["criteria_question"]
    approve.approved(
        checkout,
        criteria_world.SLUG,
        approve.Asked(by="owner", path=sheet, shown=again.shown),
    )
    after = result(lem("task", "show", criteria_world.SLUG, cwd=checkout))
    assert after["criteria_question"] is None
