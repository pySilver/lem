"""A click on a card shows "Loading ..." on it until its panel shows (criterion 2 of
`docs/plans/2026-11-29-board-card-opens-at-once.md`), a refresh or a push that comes about the click
never takes the clicked task's panel or address away (criterion 6), and a board tab that is not shown
holds no stream, so a seventh tab's click opens its panel and a hidden one shown again says
"Loading ..." until it shows the current board (criterion 7). An Artifacts file that is not the
shown one opens at a click (decision 9 of the task).

Each case holds a request with Playwright's route, so that what shows while it waits and what shows
after are asserted in that order; no case asserts a time (the plan's decision "the suite asserts no
time"). Headless Chromium says that a page behind another is visible, so a case hides a page as the
measurement's kit does: it gives the page's `visibilityState` "hidden" and dispatches
`visibilitychange`."""

import time
from typing import TYPE_CHECKING
from urllib.parse import urlsplit

from playwright.sync_api import expect

from browser.board_ui import GIFT, ROUNDING, WAIT, visit
from browser.test_keys import card, panel
from browser.test_pushes import ROUNDING_BRANCH, commit_on, live, stream_opens

if TYPE_CHECKING:
    from collections.abc import Callable

    from playwright.sync_api import BrowserContext, Page, Route

    from browser.conftest import OpenWindow
    from browser.server import Board

LOADING = "Loading ..."
REFRESH = "window.Turbo.renderStreamMessage('<turbo-stream action=\"refresh\"></turbo-stream>')"
# Each render the stream's messages ask for, and whether the page held it: a listener on the window
# runs after the board's own on the document, so it reads what they decided.
RENDERS = """
window.lemRenders = []
window.addEventListener('turbo:before-stream-render', ev => {
  window.lemRenders.push([ev.detail.newStream?.action, ev.defaultPrevented])
})
"""
HELD_PUSH = (
    "() => window.lemRenders.some(([action, held]) => action === 'replace' && held)"
)


def seen_as(page: Page, state: str) -> None:
    """The page as hidden or shown again, as a tab behind another is."""
    page.evaluate(
        """state => {
          Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => state })
          Object.defineProperty(document, 'hidden', { configurable: true, get: () => state === 'hidden' })
          document.dispatchEvent(new Event('visibilitychange'))
        }""",
        state,
    )


def holding(
    page: Page, path: str, *, frame: bool
) -> tuple[list[Route], Callable[[], None]]:
    """Hold each request of the page at `path`, the task frame's or the page's own, and give the
    held routes and a function that lets them go."""
    held: list[Route] = []

    def hold(route: Route) -> None:
        if (route.request.headers.get("turbo-frame") == "task") is frame:
            held.append(route)
        else:
            route.fallback()

    def release() -> None:
        for route in held:
            route.continue_()
        page.unroute(matches, hold)

    def matches(url: str) -> bool:
        return urlsplit(url).path == path

    page.route(matches, hold)
    return held, release


def held_one(page: Page, held: list[Route]) -> None:
    """Wait until the page sent the request that `held` holds; Playwright calls the route's
    handler while the case waits in one of its calls."""
    deadline = time.monotonic() + WAIT / 1000
    while not held and time.monotonic() < deadline:
        page.wait_for_timeout(50)
    assert len(held) == 1, held


def opens_at(
    page: Page, opens: list[dict[str, list[str]]], at: str
) -> list[dict[str, list[str]]]:
    """The opens of the page's stream at the address `at`, once one came. Turbo fires the frame's
    load a few animation frames after the panel shows, and the page opens its stream at the new
    address at that load, so the old stream may still say "live" while the panel shows."""
    deadline = time.monotonic() + WAIT / 1000
    found = [each for each in opens if each["at"] == [at]]
    while not found and time.monotonic() < deadline:
        page.wait_for_timeout(50)
        found = [each for each in opens if each["at"] == [at]]
    return found


def opened(board: Board, window: OpenWindow) -> Page:
    page = window().pages[0]
    page.add_init_script(RENDERS)
    visit(page, f"{board.url}/", "#kanban")
    live(page)
    return page


def clicked(page: Page, slug: str) -> None:
    card(page, slug).locator(".tc-link").click()


def test_a_click_shows_loading_on_the_card_until_its_panel_shows(
    board: Board, window: OpenWindow
) -> None:
    page = opened(board, window)
    gift = card(page, GIFT)
    held, release = holding(page, urlsplit(board.task(GIFT)).path, frame=True)
    clicked(page, GIFT)
    expect(gift).to_contain_text(LOADING)
    expect(gift.locator(".tc-time")).to_be_hidden()
    expect(page.locator("#task #panel")).to_have_count(0)
    held_one(page, held)
    release()
    panel(page, GIFT)
    expect(gift).not_to_contain_text(LOADING)
    expect(gift.locator(".tc-time")).to_be_visible()
    expect(page).to_have_url(board.task(GIFT))


def test_a_frames_fetch_that_fails_ends_the_sign_and_the_renders_it_held(
    board: Board, window: OpenWindow
) -> None:
    page = opened(board, window)
    opens = stream_opens(page)
    gift = card(page, GIFT)
    held, _ = holding(page, urlsplit(board.task(GIFT)).path, frame=True)
    clicked(page, GIFT)
    expect(gift).to_contain_text(LOADING)
    held_one(page, held)
    made = commit_on(board, ROUNDING_BRANCH, "Round the refund half up")
    page.wait_for_function(HELD_PUSH, timeout=WAIT)
    chip = card(page, ROUNDING).locator(".tag", has_text=made[:7])
    expect(chip).to_have_count(0)
    held[0].abort()
    expect(gift).not_to_contain_text(LOADING)
    expect(page.locator("#task #panel")).to_have_count(0)
    expect(page).to_have_url(f"{board.url}/")
    expect(chip).to_be_visible(timeout=WAIT)
    assert any("since" in each for each in opens)


def test_a_frames_answer_that_is_not_html_ends_the_sign_and_the_renders_it_held(
    board: Board, window: OpenWindow
) -> None:
    """A joined computer that stopped answers the frame's fetch with a 502 in plain text
    (`addons/peers/relay.py:unavailable`), as does a server error: Turbo loads no frame from it
    and fires neither a load nor a missing frame."""
    page = opened(board, window)
    opens = stream_opens(page)
    gift = card(page, GIFT)
    held, _ = holding(page, urlsplit(board.task(GIFT)).path, frame=True)
    clicked(page, GIFT)
    expect(gift).to_contain_text(LOADING)
    held_one(page, held)
    made = commit_on(board, ROUNDING_BRANCH, "Round the refund to the cent")
    page.wait_for_function(HELD_PUSH, timeout=WAIT)
    chip = card(page, ROUNDING).locator(".tag", has_text=made[:7])
    expect(chip).to_have_count(0)
    held[0].fulfill(
        status=502, content_type="text/plain", body="The other computer is not up."
    )
    expect(gift).not_to_contain_text(LOADING)
    expect(page.locator("#task #panel")).to_have_count(0)
    expect(chip).to_be_visible(timeout=WAIT)
    assert any("since" in each for each in opens)


def test_a_push_just_before_a_click_opens_the_clicked_task_with_its_address(
    board: Board, window: OpenWindow
) -> None:
    page = opened(board, window)
    made = commit_on(board, ROUNDING_BRANCH, "Round the refund half even")
    expect(card(page, ROUNDING).locator(".tag", has_text=made[:7])).to_be_visible(
        timeout=WAIT
    )
    page.wait_for_timeout(100)
    clicked(page, GIFT)
    panel(page, GIFT)
    expect(page).to_have_url(board.task(GIFT))
    live(page)
    panel(page, GIFT)
    expect(page).to_have_url(board.task(GIFT))


def test_a_refresh_visit_about_a_click_never_takes_the_clicked_panel_away(
    board: Board, window: OpenWindow
) -> None:
    page = opened(board, window)
    opens = stream_opens(page)
    workspace = urlsplit(f"{board.url}/").path
    visits, let_visits_go = holding(page, workspace, frame=False)
    # a refresh visit that already runs at the click
    page.evaluate(REFRESH)
    held_one(page, visits)
    frames, let_frames_go = holding(page, urlsplit(board.task(GIFT)).path, frame=True)
    clicked(page, GIFT)
    expect(card(page, GIFT)).to_contain_text(LOADING)
    # a refresh that comes during the frame's fetch, whose visit Turbo starts 150 ms later
    page.evaluate(REFRESH)
    let_frames_go()
    panel(page, GIFT)
    expect(page).to_have_url(board.task(GIFT))
    let_visits_go()
    at_task = opens_at(page, opens, urlsplit(board.task(GIFT)).path)
    live(page)
    panel(page, GIFT)
    expect(page).to_have_url(board.task(GIFT))
    assert len(frames) == 1
    # the click cancelled the visit that ran, so the page owed a change at its new address
    assert [each.get("since") is not None for each in at_task][:1] == [True]


def hidden_tabs(context: BrowserContext, board: Board, count: int) -> list[Page]:
    """`count` board tabs of the context, each live and then behind another tab."""
    pages = [context.pages[0], *(context.new_page() for _ in range(count - 1))]
    for page in pages:
        visit(page, f"{board.url}/", "#kanban")
        live(page)
    for page in pages:
        seen_as(page, "hidden")
    return pages


def test_six_hidden_tabs_let_a_seventh_open_a_panel_and_one_shown_again_loads_the_board(
    board: Board, window: OpenWindow
) -> None:
    context = window()
    behind = hidden_tabs(context, board, 6)
    made = commit_on(board, ROUNDING_BRANCH, "Round the refund half down")
    seventh = context.new_page()
    visit(seventh, f"{board.url}/", "#kanban")
    live(seventh)
    clicked(seventh, GIFT)
    panel(seventh, GIFT)
    expect(seventh).to_have_url(board.task(GIFT))
    back = behind[0]
    chip = card(back, ROUNDING).locator(".tag", has_text=made[:7])
    expect(chip).to_have_count(0)
    refreshes, release = holding(back, urlsplit(f"{board.url}/").path, frame=False)
    seen_as(back, "visible")
    sign = back.locator("#board-loading")
    expect(sign).to_have_text(LOADING)
    expect(sign).to_be_visible()
    held_one(back, refreshes)
    expect(sign).to_be_visible()
    release()
    expect(chip).to_be_visible(timeout=WAIT)
    expect(sign).to_have_count(0)


def test_a_click_on_an_artifact_that_is_not_shown_shows_it(
    board: Board, window: OpenWindow
) -> None:
    page = window().pages[0]
    visit(page, board.task(GIFT, "/artifacts"), "#arts-side")
    title = page.locator("#arts-view .av-title")
    shown = title.inner_text()
    other = page.locator("#arts-side a.a-doc:not(.sel)").first
    named = other.inner_text()
    other.click()
    expect(title).to_contain_text(named)
    assert title.inner_text() != shown
