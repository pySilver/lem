"""The board's own address of a task's thread in the owner's Inbox, `/HOST/WORKSPACE/inbox/SLUG`
(criterion 4 of `docs/plans/2026-12-05-one-question-one-place.md`, task 3): the link of the one
line a session shows when its question goes to the Inbox only. It finds the thread by the task
alone, row or no row, and goes there at the address the viewer reaches; with no thread yet it
says that the message is on its way, or that nothing of the task waits for the owner; with a
thread and no address the viewer reaches, it says why."""

from typing import TYPE_CHECKING

import msgspec

from fakes.records import MOMENT, record
from lem.board.views.inbox_read import Delivery, Inbox, Receipt, Saved, Sent
from lem.records.holds import BreakerHold
from lem.store import tasks
from unit.board.pages.markup import Parsed
from unit.board.service.given import DOOR, MAC, OWNER

if TYPE_CHECKING:
    from starlette.testclient import TestClient

    from unit.board.service.given import Board

SLUG = "price-rounding"
THREAD = "msg_01PRICEROUNDINGBREAKER1"
LOCAL = "http://plannotator.localhost:50026/"
TAILNET = "https://studio.example.ts.net:8443"
ADDRESS = f"/studio/shop/inbox/{SLUG}"
OWN = {"Host": f"{MAC}:{DOOR}", "Tailscale-User-Login": OWNER}


def inbox(board: Board, door: Inbox, *sent: Sent) -> None:
    """The board server's record of the Inbox: its door, and each message it sent."""
    entries = tuple(
        Delivery(
            wait=msgspec.structs.replace(one, thread_id=None),
            sent=Receipt(thread_id=one.thread_id) if one.thread_id else None,
        )
        for one in sent
    )
    saved = Saved(door=door, entries=entries)
    (board.state / "inbox.json").write_bytes(msgspec.json.encode(saved))


def breaker(thread: str | None = THREAD) -> Sent:
    """Breaker 1 of the task, in its thread `thread` (none while the Inbox did not receive
    it)."""
    key = f"breaker:{SLUG}:1"
    return Sent(key=key, task=SLUG, kind="breaker", asks=True, thread_id=thread)


def words(client: TestClient, headers: dict[str, str] | None = None) -> tuple[int, str]:
    """The status and the title of the short page at the address, asked with `headers`."""
    answer = client.get(ADDRESS, headers=headers, follow_redirects=False)
    page = Parsed(answer.text).root
    return answer.status_code, page.one(tag="h1").words()


def test_criterion_4_a_local_viewer_goes_to_the_thread_whose_row_is_gone(
    board: Board,
) -> None:
    # The breaker was helped: no row of the task waits, and its message keeps the thread.
    tasks.create(board.state, record(SLUG, status="building"))
    inbox(board, Inbox(running=True, url=LOCAL), breaker())
    answer = board.main().get(ADDRESS, follow_redirects=False)
    assert answer.status_code == 302
    assert answer.headers["location"] == f"{LOCAL}#thread={THREAD}"


def test_criterion_4_with_no_thread_and_a_wait_of_his_the_message_is_on_its_way(
    board: Board,
) -> None:
    held = BreakerHold(number=1, since=MOMENT)
    tasks.create(board.state, record(SLUG, status="building", hold=held))
    inbox(board, Inbox(running=True, url=LOCAL), breaker(None))
    assert words(board.main()) == (200, "The message is on its way")
    page = board.main().get(ADDRESS).text
    assert "Reload this page in a moment." in page
    assert f'href="/studio/shop/tasks/{SLUG}"' in page


def test_with_no_thread_and_no_wait_of_his_nothing_waits(board: Board) -> None:
    # The server withdrew the last question, which drops its entry: the task waits for
    # another, and nothing of it waits for the owner now.
    tasks.create(board.state, record(SLUG, status="queued"))
    inbox(board, Inbox(running=True, url=LOCAL))
    assert words(board.main()) == (200, "Nothing waits for the owner")


def test_through_the_door_with_no_tailnet_address_the_page_says_why(
    opened: Board,
) -> None:
    tasks.create(opened.state, record(SLUG, status="building"))
    inbox(opened, Inbox(running=True, url=LOCAL, why="no tailnet address"), breaker())
    assert words(opened.door(), OWN) == (200, "The Inbox does not open from here")
    page = opened.door().get(ADDRESS, headers=OWN).text
    assert "The Inbox has no tailnet address, so the phone cannot open it." in page
    inbox(opened, Inbox(running=True, url=LOCAL, tailnet_url=TAILNET), breaker())
    went = opened.door().get(ADDRESS, headers=OWN, follow_redirects=False)
    assert went.headers["location"] == f"{TAILNET}/#thread={THREAD}"


def test_an_unknown_task_is_not_found(board: Board) -> None:
    assert words(board.main())[0] == 404
