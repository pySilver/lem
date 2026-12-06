"""The owner's words from his Inbox: a reply in a task's thread whose whole text is "go alone", "go
alone, plan only", "with me", "busy" or "back" runs the word with the moment the Inbox took it, in
a thread found by the task's name too, and a session's `lem ask show` and `lem ask took` read it as
his word, never as an answer, and run nothing twice (criteria 1, 5, 6, 7 and 8 of
`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 3); a word refused for good gets
one message in its reply's thread, and a part of a feature that ended before the word's write is
named in a sentence of its own (`docs/plans/2026-12-06-his-inbox-words-always-answered.md`, task
2)."""

import os
from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest

from lem.app.asks import inbox_heard, inbox_words, show, took_inbox
from lem.app.owner import busy, busy_heard, heard, heard_inbox
from lem.app.tasks import alone, alone_one, listing
from lem.board import workspaces
from lem.kernel import paths
from lem.model.decisions import marks
from lem.model.owner import words
from lem.ports.plannotator_inbox import Message
from lem.ports.plannotator_list import MOST_ROWS, Far, ThreadRow
from lem.records.busy import Busy
from lem.records.decisions import Taken
from lem.records.landing.record import Landing
from lem.records.record import Record
from lem.store import busy as busy_file
from lem.store import places, tasks
from unit.asks import world as asks
from unit.landing.worlds import MERGED
from unit.owner import alone_world
from unit.owner.alone_world import LATER, MORNING, SLUG, World

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.tasks.alone_reach import Reach
    from lem.model.task.alone_word import Word
    from lem.ports.plannotator_threads import Thread

GIFT = "gift-note-in-export"
NOON = MORNING + timedelta(hours=4)
ALONE_LINE = "No longer asked: you said go alone"
CELL = "Keep an empty cell for a missing note?"


def machine_of(*found: World) -> busy_heard.Machine:
    """The machine whose board shows each of `found`, each with its own reach."""
    home = paths.home(os.environ)
    reaches = {one.checkout: one.reach for one in found}
    for one in found:
        workspaces.changed(home, str(one.checkout), add=True)

    def bind(folder: Path) -> Reach:
        return reaches[folder]

    return busy_heard.Machine(
        home=home, name="macbook", checkouts=tuple(reaches), bind=bind
    )


@pytest.fixture
def world(tmp_path: Path) -> World:
    """export-notes-in-order in its interview."""
    found = alone_world.world_of(tmp_path / "shop")
    asks.task(found.checkout)
    return found


@pytest.fixture
def inbox_world(tmp_path: Path) -> World:
    """export-notes-in-order waiting for one more fact of the owner's, no talk: its ask goes to
    his Inbox."""
    found = alone_world.world_of(tmp_path / "shop")
    asks.inbox_task(found.checkout)
    return found


def planned(world: World) -> str:
    """A message of the server's in the task's thread, which no ask of the task names, as the
    plan to read is: its thread's id."""
    sent = world.inbox.send(Message(thread=SLUG, body="# The plan to read"))
    return sent.thread_id


def thread_of(world: World) -> str:
    """The thread of the task's first ask."""
    receipt = world.read().task.asks[0].receipt
    assert receipt is not None
    return receipt.thread_id


def taken(world: World, *others: World) -> heard.Taken:
    """A session's take of the owner's words in the task's threads."""
    return heard_inbox.from_inbox(world.reach, machine_of(world, *others), SLUG)


def mark_whys(record: Record) -> list[str]:
    return [
        one.why
        for one in record.task.decisions
        if isinstance(one, Taken) and one.what == marks.REVIEW
    ]


@pytest.mark.parametrize(
    ("text", "word"),
    [
        ("go alone", "go alone"),
        ("Go alone.", "go alone"),
        ("  GO ALONE  ", "go alone"),
        ("go alone, plan only", "go alone, plan only"),
        ("Go alone, plan only.", "go alone, plan only"),
        ("With me", "with me"),
        ("busy", "busy"),
        ("Back.", "back"),
        ("go alone please", None),
        ("go alone..", None),
        ("B", None),
        ("I am busy", None),
    ],
)
def test_a_word_is_the_whole_text_in_any_case_with_or_without_a_full_stop(
    text: str, word: str | None
) -> None:
    assert words.word_of(text) == word


# ---- criterion 1: "go alone" from his phone, also with no question waiting ----


def test_go_alone_under_a_message_no_ask_names_sends_the_task_alone_at_the_inboxs_moment(
    world: World,
) -> None:
    thread = planned(world)
    reply = world.inbox.owner_reply(thread, "Go alone", at=MORNING)
    (one,) = taken(world)
    assert (one.reply, one.word, one.took) == (reply, "go alone", True)
    assert one.said == alone.ALONE.format(slug=SLUG)
    task = world.read().task
    assert (task.mode, task.mode_since, task.plan_only) == ("alone", MORNING, False)
    assert task.heard == (reply,)
    assert mark_whys(world.read()) == ["go alone"]
    assert taken(world) == ()


def test_go_alone_takes_the_waiting_question_and_the_session_reads_no_answer_in_it(
    inbox_world: World,
) -> None:
    inbox_world.put()
    thread = thread_of(inbox_world)
    reply = inbox_world.inbox.owner_reply(thread, "go alone", at=MORNING)
    shown = show.show(inbox_world.checkout, SLUG, inbox_world.inbox, asks.SESSION)
    assert shown.replies == ()
    (one,) = taken(inbox_world)
    assert one.took
    withdrawn = [m.body for _, m in inbox_world.inbox.messages if m.supersedes]
    assert withdrawn == [ALONE_LINE]
    picks = [
        (one.what, one.chose)
        for one in inbox_world.read().task.decisions
        if isinstance(one, Taken) and one.by == "lem"
    ]
    assert (CELL, "Yes") in picks
    took = took_inbox.took(inbox_world.checkout, SLUG, reply, inbox_world.inbox)
    assert (took.recorded, took.notes) == ((), ())


def test_the_server_took_the_word_first_and_the_session_runs_nothing_twice(
    world: World,
) -> None:
    thread = planned(world)
    world.inbox.owner_reply(thread, "go alone", at=MORNING)
    record = world.read()
    found = inbox_heard.heard_in(record, (world.inbox.thread(thread),))
    machine = machine_of(world)
    first = heard.taken(world.reach, machine, SLUG, found)
    assert [one.took for one in first] == [True]
    revision = world.read().revision
    assert taken(world) == ()
    assert world.read().revision == revision
    assert heard.taken(world.reach, machine, SLUG, found)[0].said == alone.OLDER.format(
        slug=SLUG
    )


def test_a_thread_is_found_by_the_tasks_name_and_by_its_asks_receipts(
    inbox_world: World,
) -> None:
    inbox_world.put()
    asked = thread_of(inbox_world)
    gone = inbox_world.inbox.send(
        Message(thread="another-task", body="# Other")
    ).thread_id
    rows = inbox_words.rows(inbox_world.inbox)
    assert {row.thread_id for row in rows} == {asked, gone}
    assert inbox_words.ids_of(inbox_world.read(), rows) == (asked,)
    assert inbox_world.inbox.lists == [MOST_ROWS]


class Linked:
    """An Inbox whose list holds a thread of the task's name on another computer it is linked
    to, which this computer cannot read."""

    def listed(self, limit: int) -> tuple[ThreadRow, ...]:
        far = Far(name="mini")
        return (
            ThreadRow(thread_id="msg_7", thread_name=SLUG, last_person_message_id="m"),
            ThreadRow(
                thread_id="msg_8",
                thread_name=SLUG,
                last_person_message_id="m",
                machine=far,
            ),
        )

    def thread(self, thread_id: str) -> Thread:
        return pytest.fail(f"The list reads no thread: {thread_id}")


def test_a_thread_of_another_computer_is_no_thread_of_the_task(world: World) -> None:
    rows = inbox_words.rows(Linked())
    assert inbox_words.ids_of(world.read(), rows) == ("msg_7",)


# ---- criterion 5: "go alone, plan only" ----


def test_go_alone_plan_only_from_the_inbox_stops_the_task_after_its_plan(
    world: World,
) -> None:
    thread = planned(world)
    world.inbox.owner_reply(thread, "Go alone, plan only.", at=MORNING)
    (one,) = taken(world)
    assert one.word == "go alone, plan only"
    task = world.read().task
    assert (task.mode, task.plan_only) == ("alone", True)


# ---- criterion 6: "with me", and the Inbox's moment against a typed word ----


def test_with_me_from_the_inbox_brings_the_task_back_and_keeps_the_merge_his(
    world: World,
) -> None:
    thread = planned(world)
    world.inbox.owner_reply(thread, "go alone", at=MORNING)
    world.inbox.owner_reply(thread, "With me", at=LATER)
    done = taken(world)
    assert [one.word for one in done] == ["go alone", "with me"]
    task = world.read().task
    assert (task.mode, task.mode_since) == ("with-owner", LATER)
    assert task.owner_review == MORNING
    assert not listing.shown(world.checkout, SLUG).alone


def test_a_phone_word_read_late_keeps_its_place_before_a_later_typed_word(
    world: World,
) -> None:
    thread = planned(world)
    world.inbox.owner_reply(thread, "go alone", at=MORNING)
    world.said("with-me", at=LATER)
    (one,) = taken(world)
    assert one.took
    assert one.said == alone.OLDER.format(slug=SLUG)
    task = world.read().task
    assert (task.mode, task.mode_since) == ("with-owner", LATER)


# ---- criteria 7 and 8: "busy" and "back" in any task's thread ----


def test_busy_in_a_tasks_thread_sends_every_task_of_the_machine_alone(
    world: World, tmp_path: Path
) -> None:
    other = alone_world.world_of(tmp_path / "studio")
    asks.task(other.checkout, slug=GIFT, status="building", hold=None)
    thread = planned(world)
    reply = world.inbox.owner_reply(thread, "busy", at=MORNING)
    (one,) = taken(world, other)
    assert (
        one.said
        == "The owner is busy since 2026-12-05T08:00Z: every task of this machine goes alone."
    )
    said = busy_file.read(paths.home(os.environ))
    assert said is not None
    assert (said.word, said.at, said.machine) == ("busy", MORNING, "macbook")
    assert listing.shown(world.checkout, SLUG).alone_by == "busy"
    assert listing.shown(other.checkout, GIFT).alone_by == "busy"
    assert mark_whys(other.read(GIFT)) == ["busy since 2026-12-05 08:00 UTC"]
    assert world.read().task.heard == (reply,)


def test_back_in_a_tasks_thread_ends_busy_and_a_task_sent_alone_stays_alone(
    world: World, tmp_path: Path
) -> None:
    other = alone_world.world_of(tmp_path / "studio")
    asks.task(other.checkout, slug=GIFT, status="building", hold=None)
    thread = planned(world)
    world.inbox.owner_reply(thread, "busy", at=MORNING)
    taken(world, other)
    other.said("alone", at=MORNING + timedelta(minutes=5), slug=GIFT)
    world.inbox.owner_reply(thread, "Back", at=NOON)
    (one,) = taken(world, other)
    assert one.word == "back"
    said = busy_file.read(paths.home(os.environ))
    assert said is not None
    assert (said.word, said.at) == ("back", NOON)
    assert not listing.shown(world.checkout, SLUG).alone
    assert listing.shown(other.checkout, GIFT).alone_by == "word"
    assert world.read().task.owner_review == MORNING


def test_a_busy_older_than_the_back_on_the_machine_changes_nothing_in_the_file(
    world: World,
) -> None:
    home = paths.home(os.environ)
    busy.backed(home, (world.checkout,), Busy(word="back", at=NOON, machine="macbook"))
    thread = planned(world)
    world.inbox.owner_reply(thread, "busy", at=MORNING)
    (one,) = taken(world)
    assert one.took
    assert one.said.startswith("The owner's busy of 2026-12-05T08:00Z is older than")
    said = busy_file.read(home)
    assert said is not None
    assert (said.word, said.at) == ("back", NOON)


# ---- the record keeps the form Lem 0.4.24 reads ----


def test_a_task_record_of_lem_0_4_24_reads_and_a_new_one_keeps_each_of_its_keys(
    world: World,
) -> None:
    thread = planned(world)
    world.inbox.owner_reply(thread, "go alone", at=MORNING)
    taken(world)
    written = msgspec.json.decode(msgspec.json.encode(world.read()))
    old = {key: word for key, word in written["task"].items() if key != "heard"}
    assert "heard" in written["task"]
    before = msgspec.convert({**written, "task": old}, Record)
    assert before.task.heard == ()
    assert set(old) <= set(written["task"])


# ---- question 7 of the plan of 2026-12-06: a part that ended before the word's write ----


def test_go_alone_on_a_feature_whose_part_ends_before_its_write_names_it_and_tells_nothing(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    asks.task(world.checkout, slug="feature", after=("part-one",))
    asks.task(world.checkout, slug="part-one", part_of="feature")
    thread = world.inbox.send(Message(thread="feature", body="# The feature")).thread_id
    reply = world.inbox.owner_reply(thread, "go alone", at=MORNING)
    state = world.checkout / places.STATE
    gone = alone_one.gone

    def ends_first(reach: Reach, slug: str, word: Word) -> alone_one.Went:
        if slug == "part-one":
            revision = world.read(slug).revision
            tasks.update(state, slug, dropped, revision)
        return gone(reach, slug, word)

    monkeypatch.setattr(alone_one, "gone", ends_first)
    found = inbox_heard.heard_in(world.read("feature"), (world.inbox.thread(thread),))
    (one,) = heard.taken(world.reach, machine_of(world), "feature", found)
    assert one.took
    assert one.said == (
        alone.ALONE.format(slug="feature")
        + " part-one ended, and the word changes nothing there."
    )
    assert "The merge of" not in one.said
    assert world.read("feature").task.mode == "alone"
    assert world.read("part-one").task.status == "dropped"
    assert [m for _, m in world.inbox.posts if m.reply_to == reply] == []


def dropped(record: Record) -> Record:
    """The record of a part that the owner dropped."""
    return msgspec.structs.replace(
        record, task=msgspec.structs.replace(record.task, status="dropped")
    )


# ---- criterion 2 of the plan of 2026-12-06: a session's take tells a refusal once ----


def test_a_sessions_take_of_go_alone_after_the_merge_tells_the_owner_once(
    world: World,
) -> None:
    thread = planned(world)
    state = world.checkout / places.STATE
    revision = world.read().revision
    merged = Landing(merged=MERGED)
    tasks.update(
        state,
        SLUG,
        lambda one: msgspec.structs.replace(one, landing=merged),
        revision,
    )
    reply = world.inbox.owner_reply(thread, "go alone", at=MORNING)
    (one,) = taken(world)
    assert (one.took, one.said) == (
        True,
        f"{SLUG}: GitHub merged it, so go alone changes nothing",
    )
    told = [m.body for _, m in world.inbox.posts if m.reply_to == reply]
    assert told == [
        f'The owner\'s "go alone" of 08:00 UTC changed nothing, because GitHub merged {SLUG}.'
    ]
    assert world.read().task.heard == (reply,)
    assert taken(world) == ()
