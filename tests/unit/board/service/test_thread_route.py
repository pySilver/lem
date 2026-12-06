"""The board's own address of a task's thread in the owner's Inbox, `/HOST/WORKSPACE/inbox/SLUG`
(criterion 4 of `docs/plans/2026-12-05-one-question-one-place.md`, task 3): the link of the one
line a session shows when its question goes to the Inbox only. It finds the thread by the task
alone, row or no row, and goes there at the address the viewer reaches; with no thread yet it
says that the message is on its way, or that nothing of the task waits for the owner; with a
thread and no address the viewer reaches, it says why."""

import asyncio
from types import SimpleNamespace
from typing import TYPE_CHECKING

import httpx
import msgspec
from starlette.applications import Starlette

from fakes.records import MOMENT, record
from lem.addons.peers import registry, routes, table
from lem.board.views.inbox_read import Delivery, Inbox, Receipt, Saved, Sent
from lem.records.holds import BreakerHold
from lem.store import tasks
from unit.board.pages.markup import Parsed
from unit.board.service.given import DOOR, HOST, MAC, OWNER

if TYPE_CHECKING:
    from pathlib import Path

    from starlette.testclient import TestClient

    from unit.board.service.given import Board

SLUG = "price-rounding"
THREAD = "msg_01PRICEROUNDINGBREAKER1"
LOCAL = "http://plannotator.localhost:50026/"
TAILNET = "https://studio.example.ts.net:8443"
ADDRESS = f"/studio/shop/inbox/{SLUG}"
OWN = {"Host": f"{MAC}:{DOOR}", "Tailscale-User-Login": OWNER}
# The board of the other Mac, which relays the read to this board's door.
ENTRY = "http://127.0.0.1:4536"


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


def relayed(board: Board, entry: Path) -> httpx.Response:
    """The read of the address on the board of the other Mac, `entry`, which relays it to
    this board's door: its machine table names this board, and `tailscale serve` passes the
    read on with the owner's login."""
    home = entry / "alpha"
    table.change(home, HOST, DOOR)
    made = Starlette(routes=list(routes.ROUTES))
    made.state.home = home
    made.state.facts = SimpleNamespace(host="alpha", door=None)
    made.state.environ = {"HOME": str(entry), "PATH": "/usr/bin:/bin"}
    made.state.peer_own_rows = lambda request: ()

    async def address(host: str, port: int) -> str:
        assert (host, port) == (HOST, DOOR)
        return f"https://{MAC}:{DOOR}"

    door = httpx.ASGITransport(app=board.app, client=("127.0.0.1", 50002))

    async def served(request: httpx.Request) -> httpx.Response:
        request.headers["Tailscale-User-Login"] = OWNER
        return await door.handle_async_request(request)

    made.state.peer_registry = registry.Registry(
        home=home, own="alpha", address=address, transport=httpx.MockTransport(served)
    )

    async def run() -> httpx.Response:
        transport = httpx.ASGITransport(app=made, client=("127.0.0.1", 50003))
        async with httpx.AsyncClient(transport=transport, base_url=ENTRY) as client:
            return await client.get(ADDRESS, follow_redirects=False)

    return asyncio.run(run())


def test_criterion_4_a_read_a_joined_board_relays_shows_the_thread_as_a_button(
    opened: Board, tmp_path: Path
) -> None:
    # The session line's link is opened in the remote window of the other Mac, whose board
    # relays the read here: a redirect off its origin would lose its `Location` there.
    tasks.create(opened.state, record(SLUG, status="building"))
    inbox(opened, Inbox(running=True, url=LOCAL, tailnet_url=TAILNET), breaker())
    answer = relayed(opened, tmp_path)
    assert answer.status_code == 200
    page = Parsed(answer.text).root
    assert page.one(tag="h1").words() == "The thread opens in the Inbox"
    buttons = {link.attrs["href"]: link.words() for link in page.all(cls="btn")}
    assert buttons[f"{TAILNET}/#thread={THREAD}"] == "Open the thread"


def test_an_unknown_task_is_not_found(board: Board) -> None:
    assert words(board.main())[0] == 404
