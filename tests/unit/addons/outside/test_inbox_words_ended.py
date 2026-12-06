"""The owner's words in the thread of a task that ended, or that Lem refuses for good, at a look
of Lem's board server (criteria 1 and 2 of
`docs/plans/2026-12-06-his-inbox-words-always-answered.md`, tasks 1 and 2): the look reads the
thread of a task that landed, so a "busy" or a "back" in it reaches the machine; a word refused
for good gets one message in its reply's thread, which says why, and the next look sends no
second one.

Each look is the board server's own (`schedule.cycle`), at the seams that Lem had before the
plan: the door of the owner's Inbox, what the take reads and reaches in a workspace
(`words_ears.served`, the fake Inbox and the task's reach in no session), and the steps of the
look after his words, which find nothing to do. So the cases start on the code before the plan,
and fail there on what the owner sees."""

import dataclasses
import os
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest

from lem.addons.inbox import (
    digest,
    door,
    notes,
    schedule,
    store,
    words_ears,
    words_taken,
)
from lem.addons.inbox import workspace as inbox_workspace
from lem.addons.inbox.messages import Door
from lem.app.asks import inbox_heard
from lem.app.owner import busy_heard, heard
from lem.app.sessions import opening
from lem.app.tasks import listing
from lem.app.tasks.alone_reach import Reach
from lem.kernel import clock, paths
from lem.ports.plannotator_inbox import Message
from lem.ports.plannotator_list import MOST_ROWS
from lem.records.decisions import Taken as Took
from lem.records.landing.merge import MergeIntent
from lem.records.landing.record import Landing
from lem.store import busy as busy_file
from lem.store import places, tasks
from unit.asks import world as asks
from unit.owner import alone_world
from unit.owner.alone_world import INTERVIEW, MORNING, SLUG

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.records import Record as InboxRecord
    from unit.owner.alone_world import World

OPEN = Door(running=True, url="http://127.0.0.1:19080")
NOW = datetime(2026, 12, 5, 9, 0, tzinfo=UTC)
GIFT = "gift-note-in-export"
BACK_AT = MORNING + timedelta(minutes=30)
TWO_PM = datetime(2026, 12, 5, 14, 0, tzinfo=UTC)
CELL = "Keep an empty cell for a missing note?"
# The look's report of each workspace when nothing failed: "*" for the list of workspaces.
CLEAN = [("*", None), ("shop", None)]
ON_ITS_WAY = (
    'The owner\'s "go alone" of 14:00 UTC changed nothing, because the merge of '
    f"{GIFT} is on its way to GitHub, and Lem does not take it back."
)
ENDED = (
    'The owner\'s "go alone" of 14:00 UTC changed nothing, because '
    f"{GIFT} ended, and Lem changes nothing of a task that ended."
)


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


def where_of(world: World) -> places.Workspace:
    return places.workspace(world.checkout)


def home_of() -> Path:
    """Lem's home folder of the machine in the cases, which the board's rows read too."""
    return paths.home(os.environ)


def ears_of(world: World) -> words_ears.Ears:
    """What the server's take reads and reaches in the workspace: the fake Inbox, the task's
    reach in no session, and the machine of the workspace alone."""
    reach = Reach(
        here=dataclasses.replace(world.reach.here, caller=None), inbox=world.inbox
    )
    machine = busy_heard.Machine(
        home=home_of(),
        name="macbook",
        checkouts=(world.checkout,),
        bind={world.checkout: reach}.__getitem__,
    )
    return words_ears.Ears(reading=world.inbox, reach=reach, machine=machine)


def nothing(*_: object) -> None:
    """A step of the look before it that has nothing to do."""


def looked(
    world: World, ears: words_ears.Ears, monkeypatch: pytest.MonkeyPatch
) -> list[tuple[str, str | None]]:
    """One look of Lem's board server at the workspace, at NOW, its Inbox open: each report of
    the look, by the workspace's name."""

    def saved(where: places.Workspace, *_: object) -> InboxRecord:
        return store.read(where.state)

    monkeypatch.setattr(door, "status", lambda: OPEN)
    monkeypatch.setattr(words_ears, "served", lambda *_: ears)
    monkeypatch.setattr(digest, "step", nothing)
    monkeypatch.setattr(notes, "step", nothing)
    monkeypatch.setattr(inbox_workspace, "looked", saved)
    monkeypatch.setattr(clock, "now", lambda: NOW)
    target = schedule.Target(where=where_of(world), url=None, host="macbook")
    reports: list[tuple[str, str | None]] = []
    schedule.cycle(lambda: (target,), lambda name, why: reports.append((name, why)))
    return reports


def landed(world: World, slug: str = GIFT) -> str:
    """A task of the workspace that landed, with a message of Lem's in its thread: the
    thread's id."""
    asks.task(world.checkout, slug=slug, status="landed", hold=None)
    return world.inbox.send(Message(thread=slug, body="# Landed")).thread_id


def on_its_way(world: World) -> str:
    """gift-note-in-export, whose merge is on its way to GitHub, with a message of Lem's in its
    thread: the thread's id."""
    asks.task(world.checkout, slug=GIFT, status="building", hold=None)
    intent = MergeIntent(tip="1" * 40, by="merger", via="server", at=MORNING)
    state = where_of(world).state
    revision = world.read(GIFT).revision
    tasks.update(
        state,
        GIFT,
        lambda one: msgspec.structs.replace(one, landing=Landing(intent=intent)),
        revision,
    )
    return world.inbox.send(Message(thread=GIFT, body="# The pull request")).thread_id


def lem_picks(world: World) -> list[tuple[str, str | None]]:
    """Each option Lem took for the owner on export-notes-in-order."""
    decisions = world.read().task.decisions
    return [
        (one.what, one.chose)
        for one in decisions
        if isinstance(one, Took) and one.by == "lem"
    ]


def answers(world: World, reply: str) -> list[tuple[str, str]]:
    """Each message of Lem's that answers the reply `reply`: its thread, and its text."""
    return [
        (thread, message.body)
        for thread, message in world.inbox.posts
        if message.reply_to == reply
    ]


# ---- criterion 1: his words in the thread of a task that ended ----


def test_the_thread_of_a_landed_task_with_a_fresh_busy_is_read(world: World) -> None:
    thread = landed(world)
    reply = world.inbox.owner_reply(thread, "busy", at=MORNING)
    rows = world.inbox.listed(MOST_ROWS)
    assert words_taken.fresh_of(where_of(world), rows, {}) == {(GIFT, thread): reply}


def test_busy_then_back_in_a_landed_tasks_thread_each_reach_the_machine_at_its_look(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    world.put(INTERVIEW)
    thread = landed(world)
    busy = world.inbox.owner_reply(thread, "busy", at=MORNING)
    ears = ears_of(world)
    assert looked(world, ears, monkeypatch) == CLEAN
    said = busy_file.read(home_of())
    assert said is not None
    assert (said.word, said.at) == ("busy", MORNING)
    assert listing.shown(world.checkout, SLUG).alone_by == "busy"
    assert (CELL, "Yes") in lem_picks(world)
    back = world.inbox.owner_reply(thread, "back", at=BACK_AT)
    assert looked(world, ears, monkeypatch) == CLEAN
    said = busy_file.read(home_of())
    assert said is not None
    assert (said.word, said.at) == ("back", BACK_AT)
    assert not listing.shown(world.checkout, SLUG).alone
    assert world.read(GIFT).task.heard == (busy, back)


# ---- criterion 2: a word refused for good gets one message ----


def test_go_alone_on_a_task_whose_merge_is_on_its_way_gets_one_message_in_its_thread(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    thread = on_its_way(world)
    reply = world.inbox.owner_reply(thread, "go alone", at=TWO_PM)
    ears = ears_of(world)
    found = inbox_heard.heard_in(world.read(GIFT), (world.inbox.thread(thread),))
    reports = looked(world, ears, monkeypatch)
    assert answers(world, reply) == [(thread, ON_ITS_WAY)]
    assert reports == CLEAN
    task = world.read(GIFT).task
    assert (task.heard, task.mode) == ((reply,), "with-owner")
    assert looked(world, ears, monkeypatch) == CLEAN
    again = heard.taken(ears.reach, ears.machine, GIFT, found)
    assert [one.took for one in again] == [True]
    assert answers(world, reply) == [(thread, ON_ITS_WAY)]


def test_go_alone_in_a_landed_tasks_thread_gets_one_message_that_it_ended(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    thread = landed(world)
    reply = world.inbox.owner_reply(thread, "go alone", at=TWO_PM)
    ears = ears_of(world)
    reports = looked(world, ears, monkeypatch)
    assert answers(world, reply) == [(thread, ENDED)]
    assert reports == CLEAN
    assert world.read(GIFT).task.heard == (reply,)
    assert looked(world, ears, monkeypatch) == CLEAN
    assert answers(world, reply) == [(thread, ENDED)]
