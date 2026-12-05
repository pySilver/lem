"""The owner's words at each look of Lem's board server (criteria 1, 6 and 7 of
`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 3 and decision 8 of the task):
the look lists every thread of the project once, also when nothing waits; it reads a task's thread
only when the owner's last message in it is new to it; a reply that is his word runs it in no
session and wakes the task's live session; a word that waits is read again at the next look; the
list's call names any session's threads, archived ones too, with a limit that holds every task's
thread. The Inbox is the fake port, and the look's own calls go to a stand-in that answers from
it."""

import dataclasses
import json
import math
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import TYPE_CHECKING

import httpx
import msgspec
import pytest

from fakes import inbox
from lem.addons.inbox import (
    before,
    client,
    store,
    words,
    words_ears,
    words_reading,
    words_taken,
)
from lem.addons.inbox import workspace as inbox_workspace
from lem.addons.inbox.messages import Door
from lem.addons.inbox.records import Record as InboxRecord
from lem.addons.inbox.records import Taken
from lem.addons.inbox.week import Local
from lem.app.asks import inbox_words
from lem.app.owner import busy_heard, heard
from lem.app.sessions import opening
from lem.app.tasks.alone_reach import Reach
from lem.kernel.errors import Refusal
from lem.ports.plannotator_inbox import Message
from lem.ports.plannotator_list import ThreadList
from lem.ports.plannotator_threads import ThreadRead
from lem.store import places
from unit.asks import world as asks
from unit.owner import alone_world
from unit.owner.alone_world import MORNING, SLUG

if TYPE_CHECKING:
    from pathlib import Path

    from fakes.plannotator import FakePlannotator
    from lem.ports.plannotator_list import ThreadRow
    from lem.ports.plannotator_threads import Thread
    from unit.owner.alone_world import World

OPEN = Door(running=True, url="http://127.0.0.1:19080")
NOW = datetime(2026, 12, 5, 9, 0, tzinfo=UTC)


@dataclass
class Reading:
    """The look's reads of the fake Inbox, each thread it read kept."""

    fake: FakePlannotator
    read: list[str] = field(default_factory=list)

    def thread(self, thread_id: str) -> Thread:
        self.read.append(thread_id)
        return self.fake.thread(thread_id)

    def listed(self, limit: int) -> tuple[ThreadRow, ...]:
        return self.fake.listed(limit)


@dataclass
class Served:
    """The owner's Inbox at its local address: it answers read_thread from the fake, and keeps
    the arguments of each call."""

    fake: FakePlannotator
    calls: list[dict[str, object]] = field(default_factory=list)

    def transport(self) -> httpx.MockTransport:
        return httpx.MockTransport(inbox.answering(self.answer))

    def answer(self, request: httpx.Request) -> httpx.Response:
        call = json.loads(request.content)["params"]
        assert call["name"] == "read_thread"
        given = call["arguments"]
        self.calls.append(given)
        if "thread_id" in given:
            found: msgspec.Struct = ThreadRead(
                thread=self.fake.thread(given["thread_id"])
            )
        else:
            found = ThreadList(threads=self.fake.listed(int(given["limit"])))
        result = {"structuredContent": msgspec.to_builtins(found)}
        return httpx.Response(200, json={"jsonrpc": "2.0", "id": 1, "result": result})


@pytest.fixture
def world(tmp_path: Path) -> World:
    """export-notes-in-order with its live session, and a message of the server's in its
    thread that no ask names, as the plan to read is."""
    found = alone_world.world_of(tmp_path / "shop")
    asks.task(found.checkout)
    opening.open_session(found.reach.here, SLUG, "new", None, MORNING)
    found.inbox.send(Message(thread=SLUG, body="# The plan to read"))
    return found


def ears_of(world: World) -> tuple[words_ears.Ears, Reading]:
    """What the server's step reads and reaches: the fake Inbox, the task's reach in no
    session, and the machine of the one repository."""
    reading = Reading(world.inbox)
    served = Reach(
        here=dataclasses.replace(world.reach.here, caller=None), inbox=world.inbox
    )
    machine = busy_heard.Machine(
        home=world.checkout.parent / "home",
        name="macbook",
        checkouts=(world.checkout,),
        bind=lambda _: served,
    )
    return words_ears.Ears(reading=reading, reach=served, machine=machine), reading


def where_of(world: World) -> places.Workspace:
    return places.workspace(world.checkout)


def test_a_reply_under_the_servers_message_sends_the_task_alone_and_wakes_its_session(
    world: World,
) -> None:
    reply = world.inbox.owner_reply("msg_1", "go alone", at=MORNING)
    ears, reading = ears_of(world)
    assert words_taken.taken(where_of(world), ears, NOW) == ()
    task = world.read().task
    assert (task.mode, task.mode_since, task.heard) == ("alone", MORNING, (reply,))
    assert ("session-1", f"lem: {SLUG} owner") in world.terminal.told
    kept = store.read(where_of(world).state).taken
    assert kept == (Taken(thread="msg_1", message=reply),)
    assert reading.read == ["msg_1"]
    assert words_taken.taken(where_of(world), ears, NOW) == ()
    assert reading.read == ["msg_1"]
    later = world.inbox.owner_reply("msg_1", "with me", at=NOW)
    words_taken.taken(where_of(world), ears, NOW)
    assert reading.read == ["msg_1", "msg_1"]
    assert world.read().task.mode == "with-owner"
    assert store.read(where_of(world).state).taken == (
        Taken(thread="msg_1", message=later),
    )


def test_a_reply_that_is_no_word_runs_nothing_and_is_not_read_again(
    world: World,
) -> None:
    world.inbox.owner_reply("msg_1", "go alone please", at=MORNING)
    ears, reading = ears_of(world)
    revision = world.read().revision
    assert words_taken.taken(where_of(world), ears, NOW) == ()
    words_taken.taken(where_of(world), ears, NOW)
    assert world.read().revision == revision
    assert reading.read == ["msg_1"]


def test_a_word_that_waits_is_read_again_at_the_next_look(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    world.inbox.owner_reply("msg_1", "go alone", at=MORNING)
    ears, reading = ears_of(world)

    def stale(*_: object) -> str:
        raise Refusal("stale", f"{SLUG} was written 20 times", "run it again")

    monkeypatch.setattr(heard, "on_task", stale)
    (why,) = words_taken.taken(where_of(world), ears, NOW)
    assert why == f"{SLUG}: go alone: {SLUG} was written 20 times"
    assert world.read().task.heard == ()
    assert store.read(where_of(world).state).taken == ()
    monkeypatch.undo()
    assert words_taken.taken(where_of(world), ears, NOW) == ()
    assert reading.read == ["msg_1", "msg_1"]
    assert world.read().task.mode == "alone"


def test_the_list_names_every_session_archived_threads_and_a_limit_for_every_task(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    asks.task(world.checkout, slug="gift-note-in-export", status="building", hold=None)
    monkeypatch.setattr(words.door, "status", lambda: OPEN)
    served = Served(world.inbox)
    assert words.step(where_of(world), NOW, served.transport()) is None
    (listed,) = served.calls
    assert listed == {
        "asked_by": "anyone",
        "include_resolved": True,
        "limit": 2 + inbox_words.MARGIN,
        "project_path": str(world.checkout),
    }


def test_the_step_runs_at_a_look_with_nothing_waiting(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    stepped: list[places.Workspace] = []

    def step(where: places.Workspace, *_: object) -> str | None:
        stepped.append(where)
        return "the owner's words of shop: export-notes-in-order: go alone: why"

    # The look with nothing waiting returns before any call of the Inbox (`workspace.looked`).
    monkeypatch.setattr(words, "step", step)
    monkeypatch.setattr(inbox_workspace, "looked", lambda *_: InboxRecord())
    monkeypatch.setattr(before.digest, "step", lambda *_: None)
    monkeypatch.setattr(before.notes, "step", lambda *_: None)
    local = Local(host="macbook", at=NOW.astimezone())
    found = inbox_workspace.tick(where_of(world), NOW, None, local=local)
    assert stepped == [where_of(world)]
    assert (
        found.problem
        == "the owner's words of shop: export-notes-in-order: go alone: why"
    )


def test_an_inbox_record_of_lem_0_4_24_reads_and_a_new_one_keeps_each_of_its_keys(
    world: World,
) -> None:
    world.inbox.owner_reply("msg_1", "go alone", at=MORNING)
    ears, _ = ears_of(world)
    words_taken.taken(where_of(world), ears, NOW)
    written = json.loads((where_of(world).state / store.RECORD).read_bytes())
    old = {key: word for key, word in written.items() if key != "taken"}
    assert "taken" in written
    assert msgspec.convert(old, InboxRecord).taken == ()
    assert set(old) <= set(written)


def test_the_servers_list_goes_through_its_own_call_of_the_inbox(
    world: World, tmp_path: Path
) -> None:
    served = Served(world.inbox)
    with httpx.Client(transport=served.transport()) as http:
        service = client.Inbox(opened=OPEN, cwd=tmp_path, http=http, until=math.inf)
        rows = words_reading.Reading(service).listed(5)
    assert [(row.thread_id, row.thread_name) for row in rows] == [("msg_1", SLUG)]
    assert served.calls[0]["limit"] == 5
