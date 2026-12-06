"""The owner's words at each look of Lem's board server (criteria 1, 6 and 7 of
`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 3 and decision 8 of the task;
`docs/plans/2026-12-06-his-inbox-words-always-answered.md`, tasks 1 and 2): the look lists every
thread of the project once, also when nothing waits; it reads a task's thread, also of a task
that ended, only when the owner's last message in it is new to it; a reply that is his word runs
it in no session and wakes the task's live session; a word that waits is read again at the next
look; the list's call names any session's threads, archived ones too, with the most rows the
Inbox gives; of the "busy" and "back" one look finds in every workspace, only the newest runs; a
workspace whose read or bind fails is its own line; a message of a refusal for good that did not
go keeps the word for the next look. The cases that hold criteria 1 and 2 of the plan of
2026-12-06 are in `test_inbox_words_ended.py`. The Inbox is the fake port, and the look's own
calls go to a stand-in that answers from it."""

import dataclasses
import json
import math
import os
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import httpx
import msgspec
import pytest

from fakes import inbox
from lem.addons.inbox import (
    client,
    effects,
    schedule,
    store,
    words,
    words_all,
    words_ears,
    words_reading,
    words_taken,
)
from lem.addons.inbox import workspace as inbox_workspace
from lem.addons.inbox.records import Record as InboxRecord
from lem.addons.inbox.records import Taken
from lem.app.owner import busy_heard, heard, heard_kept, heard_told
from lem.app.sessions import opening
from lem.app.tasks import listing
from lem.app.tasks.alone_reach import Reach
from lem.kernel import clock, paths
from lem.kernel.errors import Refusal
from lem.ports.plannotator_inbox import Message
from lem.ports.plannotator_list import MOST_ROWS, ThreadList
from lem.ports.plannotator_threads import ThreadRead
from lem.store import busy as busy_file
from lem.store import places, tasks
from unit.addons.outside.test_inbox_words_ended import (
    BACK_AT,
    ENDED,
    GIFT,
    NOW,
    OPEN,
    TWO_PM,
    answers,
    home_of,
    landed,
    lem_picks,
    where_of,
)
from unit.asks import world as asks
from unit.owner import alone_world
from unit.owner.alone_world import INTERVIEW, MORNING, SLUG

if TYPE_CHECKING:
    from pathlib import Path

    from fakes.plannotator import FakePlannotator
    from lem.ports.plannotator_list import ThreadRow
    from lem.ports.plannotator_threads import Thread
    from unit.owner.alone_world import World

PDF = "notes-in-pdf"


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


@pytest.fixture(autouse=True)
def own_home(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Each case has a Lem home of its own: the busy file of one case is no other's."""
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))


@pytest.fixture
def world(tmp_path: Path) -> World:
    """export-notes-in-order with its live session, and a message of the server's in its
    thread that no ask names, as the plan to read is."""
    found = alone_world.world_of(tmp_path / "shop")
    asks.task(found.checkout)
    opening.open_session(found.reach.here, SLUG, "new", None, MORNING)
    found.inbox.send(Message(thread=SLUG, body="# The plan to read"))
    return found


def served_of(world: World) -> Reach:
    """The workspace's reach in no session, as the server's take has it."""
    return Reach(
        here=dataclasses.replace(world.reach.here, caller=None), inbox=world.inbox
    )


def ears_of(world: World, *others: World) -> tuple[words_ears.Ears, Reading]:
    """What the server's step reads and reaches: the fake Inbox, the task's reach in no
    session, and the machine of the workspace and of `others`."""
    reading = Reading(world.inbox)
    reaches = {one.checkout: served_of(one) for one in (world, *others)}
    machine = busy_heard.Machine(
        home=paths.home(os.environ),
        name="macbook",
        checkouts=tuple(reaches),
        bind=reaches.__getitem__,
    )
    ears = words_ears.Ears(
        reading=reading, reach=reaches[world.checkout], machine=machine
    )
    return ears, reading


def taken(world: World, ears: words_ears.Ears) -> tuple[str, ...]:
    """One look's take of the owner's words in the workspace alone."""
    (lines,) = words_all.taken_all(((where_of(world), lambda: ears),), NOW)
    return lines


def test_a_reply_under_the_servers_message_sends_the_task_alone_and_wakes_its_session(
    world: World,
) -> None:
    reply = world.inbox.owner_reply("msg_1", "go alone", at=MORNING)
    ears, reading = ears_of(world)
    assert taken(world, ears) == ()
    task = world.read().task
    assert (task.mode, task.mode_since, task.heard) == ("alone", MORNING, (reply,))
    assert ("session-1", f"lem: {SLUG} owner") in world.terminal.told
    kept = store.read(where_of(world).state).taken
    assert kept == (Taken(thread="msg_1", message=reply),)
    assert reading.read == ["msg_1"]
    assert taken(world, ears) == ()
    assert reading.read == ["msg_1"]
    later = world.inbox.owner_reply("msg_1", "with me", at=NOW)
    taken(world, ears)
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
    assert taken(world, ears) == ()
    taken(world, ears)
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
    (why,) = taken(world, ears)
    assert why == f"{SLUG}: go alone: {SLUG} was written 20 times"
    assert world.read().task.heard == ()
    assert store.read(where_of(world).state).taken == ()
    monkeypatch.undo()
    assert taken(world, ears) == ()
    assert reading.read == ["msg_1", "msg_1"]
    assert world.read().task.mode == "alone"


def test_the_list_names_every_session_archived_threads_and_the_most_rows_of_the_inbox(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    asks.task(world.checkout, slug="gift-note-in-export", status="building", hold=None)
    monkeypatch.setattr(words.door, "status", lambda: OPEN)
    served = Served(world.inbox)
    assert words.steps((where_of(world),), NOW, served.transport()) == (None,)
    (listed,) = served.calls
    assert listed == {
        "asked_by": "anyone",
        "include_resolved": True,
        "limit": MOST_ROWS,
        "project_path": str(world.checkout),
    }


def test_the_step_runs_at_a_look_with_nothing_waiting_before_the_look_of_any_workspace(
    world: World, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    studio = places.Workspace(
        checkout=tmp_path / "studio",
        lem=tmp_path / "studio" / ".lem",
        state=tmp_path / "studio" / ".lem" / "state",
    )
    done: list[str] = []

    def steps(
        wheres: tuple[places.Workspace, ...], *_: object
    ) -> tuple[str | None, ...]:
        done.append(f"words of {len(wheres)}")
        return ("the owner's words of shop: export-notes-in-order: go alone: why", None)

    def tick(where: places.Workspace, *_: object, **__: object) -> InboxRecord:
        # The look with nothing waiting returns before any call of the Inbox.
        done.append(f"look of {where.checkout.name}")
        return InboxRecord()

    monkeypatch.setattr(words, "steps", steps)
    monkeypatch.setattr(inbox_workspace, "tick", tick)
    reports: list[tuple[str, str | None]] = []
    targets = tuple(
        schedule.Target(where=where, url=None, host="macbook")
        for where in (where_of(world), studio)
    )
    schedule.cycle(lambda: targets, lambda name, why: reports.append((name, why)))
    assert done == ["words of 2", "look of shop", "look of studio"]
    assert reports == [
        ("*", None),
        ("shop", "the owner's words of shop: export-notes-in-order: go alone: why"),
        ("studio", None),
    ]


def test_an_inbox_record_of_lem_0_4_24_reads_and_a_new_one_keeps_each_of_its_keys(
    world: World,
) -> None:
    world.inbox.owner_reply("msg_1", "go alone", at=MORNING)
    ears, _ = ears_of(world)
    taken(world, ears)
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


# ---- the plan of 2026-12-06: "busy" and "back" in the threads of tasks that ended ----


def withdrawn(world: World) -> list[str]:
    """The body of each message that withdrew a question."""
    return [message.body for _, message in world.inbox.messages if message.supersedes]


def only_back_ran(world: World, busy: str, back: tuple[World, str, str]) -> None:
    """Only the newest word, "back", ran: the busy file says back, the question of
    export-notes-in-order stays open with no pick, and both replies are kept."""
    said = busy_file.read(home_of())
    assert said is not None
    assert (said.word, said.at) == ("back", BACK_AT)
    assert lem_picks(world) == []
    assert withdrawn(world) == []
    assert not listing.shown(world.checkout, SLUG).alone
    assert busy in world.read(GIFT).task.heard
    there, slug, reply = back
    assert reply in there.read(slug).task.heard


def test_a_late_busy_and_a_later_back_in_one_landed_thread_run_only_the_back(
    world: World, caplog: pytest.LogCaptureFixture
) -> None:
    world.put(INTERVIEW)
    thread = landed(world)
    busy = world.inbox.owner_reply(thread, "busy", at=MORNING)
    back = world.inbox.owner_reply(thread, "back", at=BACK_AT)
    ears, _ = ears_of(world)
    assert taken(world, ears) == ()
    only_back_ran(world, busy, (world, GIFT, back))
    line = heard_kept.NEWER.format(newer="back", at=clock.minute(BACK_AT), word="busy")
    assert line in caplog.text


def test_a_late_busy_and_a_later_back_in_the_threads_of_two_tasks_run_only_the_back(
    world: World,
) -> None:
    world.put(INTERVIEW)
    busy = world.inbox.owner_reply(landed(world), "busy", at=MORNING)
    back = world.inbox.owner_reply(landed(world, PDF), "back", at=BACK_AT)
    ears, _ = ears_of(world)
    assert taken(world, ears) == ()
    only_back_ran(world, busy, (world, PDF, back))


@pytest.mark.parametrize("busy_first", [True, False])
def test_a_late_busy_and_a_later_back_in_two_workspaces_run_only_the_back_in_any_order(
    world: World, tmp_path: Path, *, busy_first: bool
) -> None:
    world.put(INTERVIEW)
    studio = alone_world.world_of(tmp_path / "studio")
    busy = world.inbox.owner_reply(landed(world), "busy", at=MORNING)
    back = studio.inbox.owner_reply(landed(studio, PDF), "back", at=BACK_AT)
    shop_ears, _ = ears_of(world, studio)
    studio_ears, _ = ears_of(studio, world)
    pairs = (
        (where_of(world), lambda: shop_ears),
        (where_of(studio), lambda: studio_ears),
    )
    served = pairs if busy_first else pairs[::-1]
    assert words_all.taken_all(served, NOW) == ((), ())
    only_back_ran(world, busy, (studio, PDF, back))


def test_a_workspace_whose_read_fails_is_its_own_line_and_the_others_words_run(
    world: World, tmp_path: Path
) -> None:
    studio = alone_world.world_of(tmp_path / "studio")
    busy = world.inbox.owner_reply(landed(world), "busy", at=MORNING)
    shop_ears, _ = ears_of(world, studio)
    studio_ears, _ = ears_of(studio, world)
    studio.inbox.inbox_runs = False
    served = (
        (where_of(studio), lambda: studio_ears),
        (where_of(world), lambda: shop_ears),
    )
    failed, done = words_all.taken_all(served, NOW)
    assert (len(failed), done) == (1, ())
    said = busy_file.read(home_of())
    assert said is not None
    assert (said.word, said.at) == ("busy", MORNING)
    assert world.read(GIFT).task.heard == (busy,)


def test_a_workspace_whose_bind_is_refused_is_its_own_line_and_the_others_words_run(
    world: World, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    studio = alone_world.world_of(tmp_path / "studio")
    busy = world.inbox.owner_reply(landed(world), "busy", at=MORNING)
    shop_ears, _ = ears_of(world, studio)

    def served(_: object, where: places.Workspace) -> words_ears.Ears:
        if where.checkout == studio.checkout:
            raise Refusal("lem-state", "studio holds the state of Lem 0.3", "move it")
        return shop_ears

    monkeypatch.setattr(words.door, "status", lambda: OPEN)
    monkeypatch.setattr(words_ears, "served", served)
    lines = words.steps((where_of(studio), where_of(world)), NOW)
    assert lines == (f"{words.STEP} of studio: studio holds the state of Lem 0.3", None)
    said = busy_file.read(home_of())
    assert said is not None
    assert (said.word, said.at) == ("busy", MORNING)
    assert world.read(GIFT).task.heard == (busy,)


def test_each_workspaces_call_of_the_inbox_has_its_time_from_the_start_of_its_read(
    world: World, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    studio = alone_world.world_of(tmp_path / "studio")
    world.inbox.owner_reply(landed(world), "busy", at=MORNING)
    bound = {
        world.checkout: ears_of(world, studio)[0],
        studio.checkout: ears_of(studio, world)[0],
    }
    done: list[str] = []
    read = words_taken.read

    def deadline() -> float:
        done.append("time")
        return math.inf

    def served(_: object, where: places.Workspace) -> words_ears.Ears:
        done.append(f"bind {where.checkout.name}")
        return bound[where.checkout]

    def reading(
        where: places.Workspace, ears: words_ears.Ears
    ) -> tuple[words_taken.Fresh, ...]:
        done.append(f"read {where.checkout.name}")
        return read(where, ears)

    monkeypatch.setattr(words.door, "status", lambda: OPEN)
    monkeypatch.setattr(effects, "deadline", deadline)
    monkeypatch.setattr(words_ears, "served", served)
    monkeypatch.setattr(words_taken, "read", reading)
    assert words.steps((where_of(world), where_of(studio)), NOW) == (None, None)
    assert done == [
        "time",
        "bind shop",
        "read shop",
        "time",
        "bind studio",
        "read studio",
    ]


def test_go_alone_in_the_thread_of_a_landed_task_of_an_older_release_is_refused_as_ended(
    world: World,
) -> None:
    thread = landed(world)
    state = where_of(world).state
    revision = world.read(GIFT).revision
    tasks.update(
        state, GIFT, lambda one: msgspec.structs.replace(one, release="0.4.0"), revision
    )
    reply = world.inbox.owner_reply(thread, "go alone", at=MORNING)
    ears, _ = ears_of(world)
    assert taken(world, ears) == ()
    task = world.read(GIFT).task
    assert (task.heard, task.hold, task.mode) == ((reply,), None, "with-owner")
    said = [body for _, body in answers(world, reply)]
    assert said == [ENDED.replace("14:00", "08:00")]


# ---- the plan of 2026-12-06: the message of a refusal for good that did not go ----


def test_a_message_that_did_not_go_keeps_the_word_for_the_next_look(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    thread = landed(world)
    reply = world.inbox.owner_reply(thread, "go alone", at=TWO_PM)
    ears, reading = ears_of(world)

    def stopped(_: Message) -> None:
        raise Refusal("plannotator-no-inbox", "the Inbox stopped", "start it")

    monkeypatch.setattr(world.inbox, "send", stopped)
    (why,) = taken(world, ears)
    assert why.startswith(f"{GIFT}: go alone: {GIFT} is landed")
    assert why.endswith(f"{heard_told.UNTOLD}: the Inbox stopped")
    assert world.read(GIFT).task.heard == ()
    assert store.read(where_of(world).state).taken == ()
    monkeypatch.undo()
    assert taken(world, ears) == ()
    assert answers(world, reply) == [(thread, ENDED)]
    assert world.read(GIFT).task.heard == (reply,)
    assert reading.read == [thread, thread]
