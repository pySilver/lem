"""A "busy" that could not take one task's question names that task in the owner's line, with why,
and the task keeps its row in "Waits for you" while the question waits
(`docs/plans/2026-12-06-busy-line-names-what-was-left.md`, criteria 1 and 2, task 1). A read of
his replies that gives no answer leaves that task and sweeps the next; a wake that gives no
answer after the write leaves the task as went (decision 2 of the plan talk)."""

import os
from datetime import UTC, datetime
from typing import TYPE_CHECKING

import pytest

from lem.app.asks import put, recorded
from lem.app.owner import busy
from lem.app.owner.busy_repos import Swept
from lem.app.sessions.opening import open_session
from lem.kernel import paths
from lem.model.owner import held, turns
from lem.model.owner.alone import alone
from lem.model.owner.looks import Look
from lem.ports.faults import Unanswered
from lem.records.busy import Busy
from lem.store import busy as busy_file
from unit.asks import world as asks
from unit.owner import alone_world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.tasks.alone_reach import Reach
    from lem.ports.plannotator_threads import Thread
    from unit.owner.alone_world import World

EIGHT = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)
BUSY = Busy(word="busy", at=EIGHT, machine="macbook")
EXPORT = alone_world.SLUG
GIFT = "gift-note-in-export"
LOGIN = "fix-the-login"
# The why of `inbox.running`, in the words that criterion 9 of
# `docs/plans/2026-12-05-one-question-one-place.md` gives it: one place for each question.
STOPPED = (
    "the Plannotator Inbox does not run (its state is stopped), and this question of Lem's goes "
    "to the owner there alone"
)
TODAY = (
    "The owner is busy since 2026-12-05T08:00Z: every task of this machine goes alone."
)
LEFT_LINE = (
    "The owner is busy since 2026-12-05T08:00Z: every task of this machine goes alone but "
    f"{EXPORT} ({STOPPED}); Lem tries each again when the Inbox answers."
)
LOGIN_ASK = """# The login

:::question
Keep the old login page for a week?

- [ ] Yes
- [ ] No

Recommended: Yes
:::
"""


def home() -> Path:
    return paths.home(os.environ)


def busied(where: World) -> busy.Heard:
    """The owner's "busy" at 08:00 on the machine whose board shows `where`."""

    def bind(folder: Path) -> Reach:
        assert folder == where.checkout
        return where.reach

    return busy.busied(home(), (where.checkout,), BUSY, bind)


def waits_for_him(where: World, slug: str = EXPORT) -> list[str]:
    """The tasks of the rows of `slug` in "Waits for you", with the machine's word."""
    look = Look(record=where.read(slug), busy=busy_file.read(home()))
    return [row.task for row in held.hold_rows(look)]


def open_questions(where: World, slug: str = EXPORT) -> bool:
    return all(
        one.state == "open"
        for ask in where.read(slug).task.asks
        for one in ask.questions
    )


def withdrawals(where: World) -> list[str]:
    return [m.body for _, m in where.inbox.messages if m.supersedes]


@pytest.fixture
def shop(tmp_path: Path) -> World:
    """export-notes-in-order in its interview, its ask in his Inbox as Lem 0.4.23 sent it (a
    talk's question waits in the session today), and gift-note-in-export in its build."""
    found = alone_world.world_of(tmp_path / "shop")
    asks.task(found.checkout)
    asks.task(found.checkout, slug=GIFT, status="building", hold=None)
    found.put()
    alone_world.sent_as_before(found)
    return found


def heard_with(*left: str) -> busy.Heard:
    repository = Swept(checkout="/work/shop", left=left)
    return busy.heard_of(BUSY, (repository,), written=True)


def test_the_busy_line_names_each_task_it_left_with_why() -> None:
    left = heard_with(f"{EXPORT}: {STOPPED}")
    assert busy.line_of(BUSY, left) == LEFT_LINE
    assert busy.line_of(BUSY, heard_with()) == TODAY


def test_the_busy_line_names_a_repository_that_is_no_workspace_as_a_repository() -> (
    None
):
    why = "Lem is not set up in /work/shop: it has no .lem folder"
    assert busy.line_of(BUSY, heard_with(why)) == (
        "The owner is busy since 2026-12-05T08:00Z: every task of this machine goes alone "
        f"but the repository /work/shop ({why})."
    )


def test_his_turn_under_busy_holds_while_a_question_the_sweep_takes_is_open(
    shop: World,
) -> None:
    asked = shop.read().task
    assert alone(asked, BUSY).by == "busy"
    assert turns.his_turn(asked, BUSY)
    busied(shop)
    swept = shop.read().task
    assert not open_questions(shop)
    assert not turns.his_turn(swept, BUSY)


def test_criterion_1_a_busy_with_the_inbox_down_names_the_task_it_left(
    shop: World,
) -> None:
    shop.inbox.inbox_runs = False
    heard = busied(shop)
    (repository,) = heard.repositories
    assert repository.left == (f"{EXPORT}: {STOPPED}",)
    assert [one.task for one in repository.went] == [GIFT]
    assert busy.line_of(BUSY, heard) == LEFT_LINE
    shop.inbox.inbox_runs = True
    again = busied(shop)
    assert again.repositories[0].left == ()
    assert busy.line_of(BUSY, again) == TODAY


def test_criterion_2_a_task_the_busy_left_keeps_its_row_until_a_sweep_takes_it(
    shop: World,
) -> None:
    shop.inbox.inbox_runs = False
    (repository,) = busied(shop).repositories
    assert repository.left == (f"{EXPORT}: {STOPPED}",)
    assert open_questions(shop)
    assert withdrawals(shop) == []
    assert waits_for_him(shop) == [EXPORT]
    assert waits_for_him(shop, GIFT) == []
    shop.inbox.inbox_runs = True
    busied(shop)
    assert not open_questions(shop)
    assert withdrawals(shop) == ["No longer asked: you are busy"]
    assert waits_for_him(shop) == []


def test_a_read_with_no_answer_leaves_that_task_and_sweeps_the_next(
    shop: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    asks.task(shop.checkout, slug=LOGIN)
    path = asks.ask_file(shop.checkout.parent / "login", LOGIN_ASK)
    put.put(
        shop.checkout,
        LOGIN,
        recorded.Asked(path=path, claude=asks.SESSION),
        shop.inbox,
    )
    alone_world.sent_as_before(shop, LOGIN)
    inbox = shop.inbox
    reads = inbox.thread

    def timed_out(thread_id: str) -> Thread:
        monkeypatch.setattr(inbox, "thread", reads)
        raise Unanswered("plannotator", "read_thread timed out")

    monkeypatch.setattr(inbox, "thread", timed_out)
    heard = busied(shop)
    (repository,) = heard.repositories
    assert repository.left == (f"{EXPORT}: plannotator: read_thread timed out",)
    assert {one.task for one in repository.went} == {GIFT, LOGIN}
    assert open_questions(shop)
    assert not open_questions(shop, LOGIN)
    assert waits_for_him(shop) == [EXPORT]
    assert waits_for_him(shop, LOGIN) == []
    assert busy.line_of(BUSY, heard) == (
        "The owner is busy since 2026-12-05T08:00Z: every task of this machine goes alone "
        f"but {EXPORT} (plannotator: read_thread timed out); Lem tries each again when the "
        "Inbox answers."
    )


def test_a_wake_with_no_answer_after_the_write_leaves_the_task_as_went(
    shop: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    open_session(shop.reach.here, EXPORT, "new", None, EIGHT)

    def no_answer(session: str, line: str) -> None:
        raise Unanswered("agtermctl", "send-text timed out")

    monkeypatch.setattr(shop.terminal, "tell", no_answer)
    heard = busied(shop)
    (repository,) = heard.repositories
    assert repository.left == ()
    (went,) = [one for one in repository.went if one.task == EXPORT]
    assert (went.changed, went.woke) == (True, False)
    assert went.unwoken == "agtermctl: send-text timed out"
    assert not open_questions(shop)
    assert waits_for_him(shop) == []
    assert busy.line_of(BUSY, heard) == TODAY
