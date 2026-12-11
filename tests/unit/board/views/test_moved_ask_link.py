"""The board links the thread of a moved ask (criterion 4 of
`docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`, task 5): after the Inbox took the
moved ask of a talk, the task's panel, its row of what waits and the board's address of its
thread go to that thread, though the server's delivery entries hold no ask; while the moved ask
has no receipt, its questions are still in the session, and nothing links."""

import dataclasses
from typing import TYPE_CHECKING

import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import moving
from lem.board.views import owed, thread_why
from lem.board.views.inbox_read import Inbox
from lem.board.views.panel import inbox
from lem.board.views.panel.panel import panel
from lem.board.views.waits.rows import wait
from lem.board.views.world import Seen
from lem.kernel import clock
from lem.store import places
from unit.asks import world as asks
from unit.board.views.small import live, world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.views.world import World

LOCAL = "http://127.0.0.1:19432"
TAILNET = "http://studio.tail1234.ts.net:19432"
# The server's record: the Inbox runs, and none of its delivery entries names the task.
RUNNING = Inbox(running=True, url=LOCAL, tailnet_url=TAILNET)
ANSWER = "Answer in the Inbox, or type your answer in the task’s session on the Mac."


@pytest.fixture
def fake() -> FakePlannotator:
    """The owner's Inbox on this Mac."""
    return FakePlannotator(session=asks.SESSION)


@pytest.fixture
def checkout(tmp_path: Path, fake: FakePlannotator) -> Path:
    """The task in its interview, a talk: its page of three questions waits in the session, as
    Lem 0.4.27 put a talk's page (`asks.session_page`)."""
    found = asks.workspace(tmp_path / "shop")
    asks.task(found)
    path = asks.ask_file(tmp_path / "session", asks.INTERVIEW_ASK)
    asks.session_page(found, path)
    assert fake.messages == []
    return found


def where(checkout: Path) -> tuple[Path, str]:
    """The task's state folder and its slug."""
    return checkout / places.STATE, asks.SLUG


def board_of(checkout: Path) -> World:
    """The board's world of the task as its record stands, with its live session, and the
    server's record of the Inbox, which names nothing of the task."""
    seen = Seen(record=asks.read(checkout), session=live())
    return dataclasses.replace(world(seen), inbox=RUNNING)


def link_of(thread: str) -> str:
    """The thread's address at the Inbox's own address, as a page at the Mac opens it."""
    return f"{LOCAL}/#thread={thread}"


def test_criterion_4_the_panel_links_the_thread_of_the_moved_ask(
    checkout: Path, fake: FakePlannotator
) -> None:
    moved = moving.sent(fake, where(checkout), clock.now())
    assert moved is not None
    assert moved.receipt is not None
    shown = board_of(checkout)
    rows = owed.of_task(shown, asks.SLUG)
    assert rows
    link = link_of(moved.receipt.thread_id)
    assert inbox.inbox_of(shown, asks.SLUG, rows) == inbox.Said(thread=link, asks=True)
    overview = panel(shown, asks.SLUG, "overview").overview
    assert overview is not None
    ways = overview.now.ways
    assert [(one.said, one.link.href if one.link else None) for one in ways] == [
        (ANSWER, link)
    ]
    # The row of what waits links the same thread, and so does the board's own address.
    (seen,) = shown.tasks
    row = wait(shown, seen, rows[0], rows)
    assert row.inbox is not None
    assert row.inbox.href == link
    assert thread_why.linked(shown, asks.SLUG) == link


def test_a_moved_ask_the_inbox_has_not_taken_links_nothing(
    checkout: Path, fake: FakePlannotator
) -> None:
    frozen = moving.frozen(where(checkout), clock.now())
    assert frozen is not None
    assert frozen.receipt is None
    shown = board_of(checkout)
    rows = owed.of_task(shown, asks.SLUG)
    assert inbox.inbox_of(shown, asks.SLUG, rows) is None
    assert not fake.messages
