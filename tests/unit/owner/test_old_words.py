"""The owner's words "go alone" and "with me" are no commands and no words of the Inbox any more
(`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 4; criteria 5 and 6): a
reply in a task's thread whose text is one of them is a reply like any other, which `lem ask show`
lists and `lem ask took --inbox` gives as his words, and the task stays as it was; a reply that
Lem 0.4.26 took as his word, whose id is on the task's record (`Task.heard`), never comes back as
a reply to an ask, in `lem ask show`, in `lem ask took --inbox`, in the server's wake or under an
old note; and the task's threads are still found as before, by its asks' receipts and its name.
"""

from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.records import MOMENT, record
from lem.addons.inbox import records as inbox_records
from lem.addons.inbox import store as inbox_store
from lem.app.asks import inbox_words, old_listed, replies, show, took_inbox
from lem.model.task import build_word
from lem.ports.plannotator_inbox import Message
from lem.ports.plannotator_list import MOST_ROWS, Far, ThreadRow
from lem.store import places, tasks
from unit.asks import world as asks
from unit.owner import alone_world
from unit.owner.alone_world import LATER, MORNING, SLUG, World

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_threads import Thread

NOON = MORNING + timedelta(hours=4)
WORDS = ("go alone", "Go alone, plan only.", "With me", "with me")


@pytest.fixture
def world(tmp_path: Path) -> World:
    """export-notes-in-order waiting for one more fact of the owner's, no talk: its ask is in
    his Inbox."""
    found = alone_world.world_of(tmp_path / "shop")
    asks.inbox_task(found.checkout)
    found.put()
    return found


def thread_of(world: World) -> tuple[str, str]:
    """The thread of the task's first ask, and the ask's message in it."""
    receipt = world.read().task.asks[0].receipt
    assert receipt is not None
    return receipt.thread_id, receipt.message_id


def listed(world: World) -> list[str]:
    """The ids of his replies that `lem ask show SLUG` lists."""
    shown = show.show(world.checkout, SLUG, world.inbox, asks.SESSION)
    return [one.id for one in shown.replies]


def heard_before(world: World, *replies: str) -> None:
    """The replies `replies` on the task's record as Lem 0.4.26 kept the replies it took as the
    owner's word."""
    state = world.checkout / places.STATE
    now = world.read()
    tasks.update(
        state,
        SLUG,
        lambda one: msgspec.structs.replace(
            one, task=msgspec.structs.replace(one.task, heard=replies)
        ),
        now.revision,
    )


# ---- criterion 5: the words are replies like any other text ----


@pytest.mark.parametrize("said", WORDS)
def test_a_word_of_lem_0_4_26_in_a_tasks_thread_is_a_reply_like_any_other(
    world: World, said: str
) -> None:
    thread, _ = thread_of(world)
    before = world.read().task
    reply = world.inbox.owner_reply(thread, said, at=MORNING)
    assert listed(world) == [reply]
    took = took_inbox.took(world.checkout, SLUG, reply, world.inbox)
    assert [(one.reply, one.words) for one in took.notes] == [(reply, said)]
    after = world.read().task
    assert (after.mode, after.mode_since, after.plan_only) == (
        before.mode,
        before.mode_since,
        before.plan_only,
    )
    assert (after.heard, after.owner_review) == ((), None)
    withdrawn = [m for _, m in world.inbox.messages if m.supersedes]
    assert withdrawn == []


# ---- criterion 6: a reply that Lem 0.4.26 took as his word never comes back ----


def test_a_reply_lem_0_4_26_took_as_his_word_never_comes_back_as_a_reply(
    world: World,
) -> None:
    thread, message = thread_of(world)
    taken = world.inbox.owner_reply(thread, "go alone", at=MORNING)
    heard_before(world, taken)
    later = world.inbox.owner_reply(thread, "go alone", at=LATER)
    assert listed(world) == [later]
    took = took_inbox.took(world.checkout, SLUG, later, world.inbox)
    assert [one.reply for one in took.notes] == [later]
    found = world.inbox.thread(thread)
    after = replies.owners_after(found, message, world.read().task.heard)
    assert [one.id for one in after] == [later]
    under_note = old_listed.replies_to(found, message, (taken,))
    assert [one.id for one in under_note] == [later]


def test_a_reply_lem_0_4_26_took_as_busy_is_skipped_by_its_id_not_by_its_text(
    world: World,
) -> None:
    thread, _ = thread_of(world)
    taken = world.inbox.owner_reply(thread, "busy", at=MORNING)
    later = world.inbox.owner_reply(thread, "busy", at=LATER)
    heard_before(world, taken)
    assert listed(world) == [later]


# ---- the Inbox record keeps what the look of 0.4.26 kept ----


def test_an_inbox_record_of_lem_0_4_26_keeps_its_taken_threads_at_the_next_write(
    tmp_path: Path,
) -> None:
    state = asks.workspace(tmp_path / "shop") / places.STATE
    old = {"problem": None, "taken": [{"thread": "thr_1", "message": "msg_4"}]}
    (state / inbox_store.RECORD).write_bytes(msgspec.json.encode(old))
    before = inbox_store.read(state)
    after = msgspec.structs.replace(before, problem="the door is closed")
    inbox_store.write(state, before, after, MOMENT)
    written = msgspec.json.decode((state / inbox_store.RECORD).read_bytes())
    assert written["taken"] == old["taken"]
    assert inbox_store.read(state).taken == (
        inbox_records.Taken(thread="thr_1", message="msg_4"),
    )


# ---- the stop after the plan of "go alone, plan only" of 0.4.26 ----


def test_build_it_clears_the_stop_and_its_mark() -> None:
    waiting = record(
        SLUG, status="planned", mode="alone", plan_only=True, plan_only_word=True
    )
    built = build_word.built(waiting, line="the owner builds the plan", now=NOON)
    assert (built.task.plan_only, built.task.plan_only_word) == (False, False)


# ---- the task's threads, which `lem ask took --inbox` reads ----


def test_a_thread_is_found_by_the_tasks_name_and_by_its_asks_receipts(
    world: World,
) -> None:
    asked, _ = thread_of(world)
    gone = world.inbox.send(Message(thread="another-task", body="# Other")).thread_id
    rows = inbox_words.rows(world.inbox)
    assert {row.thread_id for row in rows} == {asked, gone}
    assert inbox_words.ids_of(world.read(), rows) == (asked,)
    assert world.inbox.lists == [MOST_ROWS]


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
    assert inbox_words.ids_of(world.read(), rows) == (
        thread_of(world)[0],
        "msg_7",
    )
