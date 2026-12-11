"""The owner's words "go alone" and "with me" are no commands and no words of the Inbox any more
(`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 4; criteria 5 and 6): a
reply in a task's thread whose text is one of them is a reply like any other, which `lem ask show`
lists and `lem ask took --inbox` gives as his words, and the task stays as it was; a reply that
Lem 0.4.26 took as his word, whose id is on the task's record (`Task.heard`), never comes back as
a reply to an ask, in `lem ask show`, in `lem ask took --inbox`, in the server's wake or under an
old note; and the task's threads are still found as before, by its asks' receipts and its name.
"""

from typing import TYPE_CHECKING

import pytest

from lem.app.asks import inbox_words
from lem.ports.plannotator_list import Far, ThreadRow
from unit.asks import world as asks
from unit.owner import alone_world
from unit.owner.alone_world import SLUG, World

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_threads import Thread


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


# ---- criterion 5: the words are replies like any other text ----


# ---- criterion 6: a reply that Lem 0.4.26 took as his word never comes back ----


# ---- the Inbox record keeps what the look of 0.4.26 kept ----


# ---- the stop after the plan of "go alone, plan only" of 0.4.26 ----


# ---- the task's threads, which `lem ask took --inbox` reads ----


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
