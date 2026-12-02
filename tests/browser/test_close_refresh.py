"""Keep the phone's page and waits in step with the board's stream."""

import re
import time
from typing import TYPE_CHECKING
from urllib.parse import parse_qsl, urlencode, urljoin, urlsplit

import pytest
from playwright.sync_api import expect

from browser.board_ui import GIFT, RECEIPT, STREAM_WAIT, WAIT, visit
from browser.chromium import DESKTOP, PHONE
from browser.test_keys import card, panel, seed
from fixtures.board import beside
from lem.board import workspaces
from lem.store import places

if TYPE_CHECKING:
    from playwright.sync_api import APIResponse, Page, Route

    from browser.conftest import OpenWindow
    from browser.server import Board


def count_on(page: Page) -> int:
    return int(page.locator(".m-waits span").inner_text())


def counts(page: Page, count: int) -> None:
    page.wait_for_function(
        """count => document.querySelector('.m-waits span')?.textContent === count
                  && document.querySelector('#side .side-head em')?.textContent === count""",
        arg=str(count),
        timeout=STREAM_WAIT,
    )


def server_count(page: Page, board: Board) -> int:
    """Read the workspace's waits count from the API."""
    url = urljoin(board.url, "/api/workspaces")
    path = str(board.checkout)
    reply = page.request.get(url, timeout=STREAM_WAIT)
    assert reply.ok, f"{url}: HTTP {reply.status}"
    [row] = [row for row in reply.json() if row.get("path") == path]
    return int(row["waits"])


def live(page: Page) -> None:
    expect(page.locator("#status .st-live")).to_contain_text("live", timeout=WAIT)


def test_an_open_phone_panel_and_both_badges_survive_a_stream_refresh(
    board: Board, window: OpenWindow
) -> None:
    phone = window(PHONE, phone=True).pages[0]
    visit(phone, f"{board.url}/", "#kanban")
    before = count_on(phone)
    card(phone, GIFT).locator(".tc-link").tap()
    panel(phone, GIFT)
    live(phone)
    seed(board, "a-phone-wait", "A new interview", waits=True)
    counts(phone, before + 1)
    panel(phone, GIFT)
    expect(phone.locator("#ptab-overview")).to_have_attribute("aria-current", "page")


def test_back_from_criteria_restores_the_overview_then_counts_the_new_file(
    board: Board, window: OpenWindow
) -> None:
    phone = window(PHONE, phone=True).pages[0]
    overview = board.task(GIFT)
    visit(phone, overview, "#panel")
    artifacts = phone.locator("#ptab-artifacts em")
    count = int(artifacts.inner_text())
    phone.locator("#ptab-criteria").tap()
    expect(phone.locator("#ptab-criteria")).to_have_attribute("aria-current", "page")
    phone.evaluate("""() => {
      document.addEventListener('turbo:visit', event => {
        if (event.detail.action !== 'restore') return
        document.addEventListener('turbo:load', () => {
          window.restoredCount = document.querySelector('#ptab-artifacts em')?.textContent
        }, { once: true })
      })
    }""")
    folder = places.task_folder(board.state, GIFT)
    before = board.record(GIFT)
    beside.write(folder / "bench-notes.md", "A file with no journal entry.\n")
    expect(artifacts).to_have_text(str(count + 1), timeout=STREAM_WAIT)
    # Observe the restored snapshot before the stream's refresh can replace it.
    phone.go_back()
    phone.wait_for_url(lambda url: urlsplit(url).path == urlsplit(overview).path)
    expect(phone.locator("#ptab-overview")).to_have_attribute("aria-current", "page")
    assert phone.evaluate("window.restoredCount") == str(count)
    expect(artifacts).to_have_text(str(count + 1), timeout=STREAM_WAIT)
    assert board.record(GIFT) == before


def test_a_silent_open_stream_reconnects_and_catches_up_both_phone_badges(
    board: Board, window: OpenWindow
) -> None:
    phone = window(PHONE, phone=True).pages[0]
    visit(phone, f"{board.url}/", "#kanban")
    live(phone)
    before = count_on(phone)
    board.stream_silent.set()
    reconnect = re.compile(r"/stream(?:\?|$)")
    phone.route("**/api/server", lambda route: route.abort())
    phone.route(reconnect, lambda route: route.abort())
    seed(board, "a-wait-while-disconnected", "A new interview", waits=True)
    expect(phone.locator("#status .st-live")).to_have_text(
        "reconnecting", timeout=30_000
    )
    assert count_on(phone) == before
    board.stream_silent.clear()
    phone.unroute("**/api/server")
    phone.unroute(reconnect)
    live(phone)
    counts(phone, before + 1)


# The stream controller's poll while its stream is down, in ms (`controllers/stream.js`).
POLL_MS = 10_000


def empty_bad_gateway(route: Route) -> None:
    """What the tailnet door answers while the board server behind it is gone."""
    route.fulfill(status=502, body="")


def opened_behind(page: Page) -> None:
    """Open the page's stream again with a version the page does not show, so that the server
    starts it with the page's refresh (`board/stream.py`, `pushing`).

    A change of the workspace reaches an open page as pushes of the parts it changed, which
    fetch nothing, so a case that needs the page to read its address forces the refresh.
    """
    page.evaluate("""() => {
      for (const token of document.querySelectorAll('[data-stream-rendered]')) {
        token.dataset.streamRendered = 'a-version-before'
      }
      document.dispatchEvent(new Event('lem:prefs'))
    }""")


@pytest.mark.parametrize("phone", (True, False), ids=("phone", "desktop"))
def test_a_lost_server_never_blanks_the_task_s_page_and_the_page_catches_up(
    board: Board, window: OpenWindow, *, phone: bool
) -> None:
    page = window(PHONE if phone else DESKTOP, phone=phone).pages[0]
    # Each change comes as the page's refresh, so the refresh after the seed meets the gone
    # server; a pushed part fetches nothing and would meet it only by chance.
    page.route(STREAM, refreshes_only)
    visit(page, board.task(RECEIPT), "#panel")
    live(page)
    quiet(page)
    address = page.url
    page.evaluate("window.stillHere = true")
    task_path = urlsplit(address).path
    page.route(lambda url: urlsplit(url).path == task_path, empty_bad_gateway)
    seed(board, "a-wait-while-the-server-is-gone", "A new interview", waits=True)
    expect(page.locator("#status .st-live")).to_have_text("reconnecting", timeout=WAIT)
    assert page.url == address
    assert page.evaluate("[window.stillHere, Boolean(document.body.textContent)]") == [
        True,
        True,
    ]
    panel(page, RECEIPT)
    page.unroute_all()
    live(page)
    expect(page.locator("#side .side-head em")).to_have_text(
        str(server_count(page, board)), timeout=STREAM_WAIT
    )
    assert page.evaluate("window.stillHere") is True


# How long the page hears nothing from its stream before the case calls it quiet, in ms: over two
# of the watch's ticks (`pages/observations.py`, TICK_SECONDS) and four of the stream's polls.
QUIET_MS = 3000


def quiet(page: Page) -> None:
    """Wait until the stream rendered nothing for QUIET_MS, so that no visit loads and no push of
    an earlier change is on its way when the case makes its own."""
    page.evaluate("""() => {
      window.lastRender = performance.now()
      document.addEventListener('turbo:before-stream-render', () => {
        window.lastRender = performance.now()
      })
    }""")
    page.wait_for_function(
        f"performance.now() - window.lastRender > {QUIET_MS}", timeout=STREAM_WAIT
    )


@pytest.mark.parametrize("phone", (True, False), ids=("phone", "desktop"))
def test_a_lost_server_says_reconnecting_after_a_quiet_page(
    board: Board, window: OpenWindow, *, phone: bool
) -> None:
    # The lost-server case above, reduced to the order that once left it "live": a quiet page,
    # then a change that leaves the status bar as it was (a new task with no journal). Pushed as
    # parts, that change fetched nothing; as the page's refresh, it meets the gone server.
    page = window(PHONE if phone else DESKTOP, phone=phone).pages[0]
    page.route(STREAM, refreshes_only)
    visit(page, board.task(RECEIPT), "#panel")
    live(page)
    quiet(page)
    task_path = urlsplit(page.url).path
    page.route(lambda url: urlsplit(url).path == task_path, empty_bad_gateway)
    seed(board, "a-wait-while-the-server-is-gone", "A new interview", waits=True)
    expect(page.locator("#status .st-live")).to_have_text("reconnecting", timeout=WAIT)
    assert page.evaluate("Boolean(document.body.textContent)") is True


def held_until_drawn(page: Page, held: list[tuple[Route, APIResponse]]) -> None:
    """Wait until the page's refresh is held, its answer drawn before the next change.

    Playwright runs the route's handler only inside a call of its own, so the wait is one.
    """
    deadline = time.monotonic() + STREAM_WAIT / 1000
    while not held:
        assert time.monotonic() < deadline, (
            "the stream's refresh never asked for the page"
        )
        page.wait_for_timeout(100)


STREAM = re.compile(r"/stream(?:\?|$)")


def refreshes_only(route: Route) -> None:
    """Open the stream with no address, so the server sends the page's refresh at each change and
    pushes no part (`board/stream.py`, `refreshed`)."""
    url = urlsplit(route.request.url)
    query = urlencode([pair for pair in parse_qsl(url.query) if pair[0] != "at"])
    route.continue_(url=url._replace(query=query).geturl())


@pytest.mark.parametrize("pushed", (False, True), ids=("refresh", "part"))
def test_a_change_that_comes_while_a_refresh_loads_still_reaches_the_page(
    board: Board, window: OpenWindow, *, pushed: bool
) -> None:
    page = window().pages[0]
    address = board.task(GIFT)
    if not pushed:
        page.route(STREAM, refreshes_only)
    visit(page, address, "#panel")
    live(page)
    page.evaluate("""() => {
      window.refreshes = 0
      window.pushes = 0
      window.loads = 0
      document.addEventListener('turbo:before-stream-render', event => {
        const action = event.detail.newStream?.action
        if (action === 'refresh') window.refreshes += 1
        if (action === 'replace') window.pushes += 1
      })
      document.addEventListener('turbo:load', () => { window.loads += 1 })
    }""")
    held: list[tuple[Route, APIResponse]] = []
    task_path = urlsplit(address).path

    def hold(route: Route) -> None:
        # The first read gets the page as the server draws it now, only later; the rest go through.
        if held:
            route.continue_()
        else:
            held.append((route, route.fetch()))

    page.route(lambda url: urlsplit(url).path == task_path, hold)
    opened_behind(page)
    page.wait_for_function("window.refreshes > 0", timeout=STREAM_WAIT)
    held_until_drawn(page, held)
    heard = page.evaluate("[window.refreshes, window.pushes]")
    seed(board, "a-wait-while-the-refresh-loads", "A new interview", waits=True)
    page.wait_for_function(
        "heard => window.refreshes > heard[0] || window.pushes > heard[1]",
        arg=heard,
        timeout=STREAM_WAIT,
    )
    # The change came as one kind alone: the parts it changed, or the page's refresh.
    refreshes, pushes = page.evaluate("[window.refreshes, window.pushes]")
    assert (refreshes == heard[0], pushes > heard[1]) == (pushed, pushed), (
        f"refreshes {heard[0]} to {refreshes}, pushes {heard[1]} to {pushes}"
    )
    # Turbo takes a stream's refresh 150 ms after it comes; the first refresh still loads then.
    page.wait_for_timeout(1000)
    loads = page.evaluate("window.loads")
    [(route, drawn)] = held
    route.fulfill(response=drawn)
    page.wait_for_function(f"window.loads > {loads}", timeout=STREAM_WAIT)
    expect(page.locator("#side .side-head em")).to_have_text(
        str(server_count(page, board)), timeout=STREAM_WAIT
    )


@pytest.mark.parametrize("phone", (True, False), ids=("phone", "desktop"))
def test_a_workspace_taken_off_the_list_shows_the_boards_page_and_stops(
    board: Board, window: OpenWindow, *, phone: bool
) -> None:
    page = window(PHONE if phone else DESKTOP, phone=phone).pages[0]
    visit(page, f"{board.url}/", "#kanban")
    live(page)
    workspaces.changed(
        board.checkout.parent / "lem-home", str(board.checkout), add=False
    )
    seed(board, "a-wait-after-the-removal", "A new interview", waits=True)
    expect(page.get_by_role("heading", name="The page did not open")).to_be_visible(
        timeout=STREAM_WAIT
    )
    expect(page.get_by_role("link", name="Workspaces")).to_be_visible()
    asked: list[str] = []
    page.on("request", lambda request: asked.append(request.url))
    page.wait_for_timeout(POLL_MS + 1000)
    assert asked == []


@pytest.mark.parametrize("phone", (True, False), ids=("phone", "desktop"))
def test_a_failed_backlog_filter_still_goes_where_the_owner_asked(
    board: Board, window: OpenWindow, *, phone: bool
) -> None:
    page = window(PHONE if phone else DESKTOP, phone=phone).pages[0]
    visit(page, f"{board.url}/backlog", "#backlog")
    live(page)
    page.route("**/backlog?only=stale", empty_bad_gateway, times=1)
    page.locator('#backlog .fchip[data-value="stale"]').click()
    page.wait_for_url("**/backlog?only=stale")
    expect(page.locator('#backlog .fchip[data-value="stale"]')).to_have_attribute(
        "aria-current", "true", timeout=WAIT
    )
