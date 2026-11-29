"""A board page that stayed open for hours: its page refreshes keep no old copy of the page in memory,
and its logo still shows the day picture in light and the night one in dark (decision 10 of the task
board-card-opens-at-once), a click after 500 pushes opens the clicked card's panel at its address
(criterion 1 of `docs/plans/2026-11-29-board-card-opens-at-once.md`), and a refresh that found no
server leaves the next refresh working (decision 21).

No case asserts a time (the plan's decision "the suite asserts no time"); the times are the
measurement kit's, in the task's report. Each case counts what the page holds or shows."""

from typing import TYPE_CHECKING
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import expect

from browser.board_ui import GIFT, STOCK, WAIT, visit
from browser.test_keys import card, panel
from browser.test_pushes import live

if TYPE_CHECKING:
    from playwright.sync_api import Page, Route

    from browser.conftest import OpenWindow
    from browser.server import Board

REFRESHES = 20
PUSHES = 500
# A page refresh every this many pushes, as the stream sends one for a change outside every part
REFRESH_EVERY = 50

# One page `refresh` as the stream sends it, rendered through Turbo's stream path, and the page's
# render that ends it (a morph of the whole page fires `turbo:render`, a push of parts does not).
REFRESHED = """async () => {
  const rendered = new Promise(done => document.addEventListener('turbo:render', done, { once: true }))
  window.Turbo.renderStreamMessage('<turbo-stream action="refresh"></turbo-stream>')
  await rendered
}"""

# `count` pushes of a card's part, each a Turbo Stream `replace` with `method="morph"` of the card
# `slug` with a new title, as the server sends a changed card, through the path an EventSource message
# takes (`Turbo.renderStreamMessage`); a page refresh every `every` pushes. Each push ends with
# app.js's `turbo:morph` that says `pushed`, each refresh with its `turbo:render`. It gives how many
# pushes showed their title on the card.
PUSHED = """async ([slug, count, every]) => {
  const ended = (name, pushed) => new Promise(done => {
    const heard = ev => {
      if (pushed && !ev.detail?.pushed) return
      document.removeEventListener(name, heard)
      done()
    }
    document.addEventListener(name, heard)
  })
  const shown = () => document.querySelector(`#card-${slug} .tc-title`).textContent
  const title = shown()
  const titles = []
  for (let number = 1; number <= count; number++) {
    const part = document.getElementById(`card-${slug}`).cloneNode(true)
    part.querySelector('.tc-title').textContent = `${title} (${number})`
    let end = ended('turbo:morph', true)
    window.Turbo.renderStreamMessage(
      `<turbo-stream action="replace" method="morph" target="card-${slug}"><template>${part.outerHTML}</template></turbo-stream>`)
    await end
    if (shown() === `${title} (${number})`) titles.push(number)
    if (number % every) continue
    end = ended('turbo:render', false)
    window.Turbo.renderStreamMessage('<turbo-stream action="refresh"></turbo-stream>')
    await end
  }
  return titles.length
}"""

# Every element the page's heap still holds, after a garbage collection, that is out of the document
# and has the id `stage`: an old copy of the page's main part. The objects found include the element
# prototypes themselves, whose getters throw, so each read is guarded.
DETACHED_STAGES = """function () {
  const old = each => {
    try { return each.id === 'stage' && !each.isConnected } catch { return false }
  }
  return this.filter(old).length
}"""

FAILED = """() => {
  window.lemRefreshFailed = 0
  document.addEventListener('lem:refresh-failed', () => { window.lemRefreshFailed++ })
}"""


def old_stages(page: Page) -> int:
    """How many old copies of the page's `#stage` the page's heap holds after a collection."""
    cdp = page.context.new_cdp_session(page)
    try:
        cdp.send("HeapProfiler.collectGarbage")
        prototype = cdp.send(
            "Runtime.evaluate", {"expression": "HTMLElement.prototype"}
        )
        found = cdp.send(
            "Runtime.queryObjects",
            {"prototypeObjectId": prototype["result"]["objectId"]},
        )
        counted = cdp.send(
            "Runtime.callFunctionOn",
            {
                "objectId": found["objects"]["objectId"],
                "functionDeclaration": DETACHED_STAGES,
                "returnByValue": True,
            },
        )
    finally:
        cdp.detach()
    return int(counted["result"]["value"])


def opened(board: Board, window: OpenWindow) -> Page:
    page = window().pages[0]
    visit(page, f"{board.url}/", "#kanban")
    live(page)
    return page


def test_page_refreshes_keep_no_old_copy_of_the_page(
    board: Board, window: OpenWindow
) -> None:
    page = opened(board, window)
    for _ in range(REFRESHES):
        page.evaluate(REFRESHED)
    expect(page.locator("#kanban")).to_be_visible()
    # one copy may stay as the last fetched page; one for each refresh is the leak
    old = old_stages(page)
    assert old <= 1, f"{old} old copies of the page after {REFRESHES} refreshes"
    expect(page.locator("#brand .mark img")).to_have_count(2)


@pytest.mark.parametrize(
    ("dark", "shown", "hidden"), [(False, "day", "night"), (True, "night", "day")]
)
def test_the_logo_shows_its_day_picture_in_light_and_its_night_picture_in_dark(
    board: Board, window: OpenWindow, *, dark: bool, shown: str, hidden: str
) -> None:
    page = window(dark=dark).pages[0]
    visit(page, f"{board.url}/", "#kanban")
    expect(page.locator(f"#brand .mark img.{shown}")).to_be_visible()
    expect(page.locator(f"#brand .mark img.{hidden}")).to_be_hidden()
    page.evaluate(REFRESHED)
    expect(page.locator(f"#brand .mark img.{shown}")).to_be_visible()
    expect(page.locator(f"#brand .mark img.{hidden}")).to_be_hidden()


def test_a_click_after_500_pushes_opens_the_clicked_cards_panel_at_its_address(
    board: Board, window: OpenWindow
) -> None:
    page = opened(board, window)
    shown = page.evaluate(PUSHED, [STOCK, PUSHES, REFRESH_EVERY])
    assert shown == PUSHES, f"{shown} of {PUSHES} pushes showed their title"
    card(page, GIFT).locator(".tc-link").click()
    panel(page, GIFT)
    expect(page).to_have_url(board.task(GIFT))
    live(page)
    panel(page, GIFT)
    expect(page).to_have_url(board.task(GIFT))


def test_a_refresh_that_found_no_server_leaves_the_next_refresh_working(
    board: Board, window: OpenWindow
) -> None:
    page = opened(board, window)
    page.evaluate(FAILED)
    workspace = urlsplit(f"{board.url}/").path

    def lost(route: Route) -> None:
        route.abort("connectionrefused")

    def matches(url: str) -> bool:
        return urlsplit(url).path == workspace

    page.route(matches, lost, times=1)
    page.evaluate(
        "window.Turbo.renderStreamMessage('<turbo-stream action=\"refresh\"></turbo-stream>')"
    )
    page.wait_for_function("() => window.lemRefreshFailed === 1", timeout=WAIT)
    expect(page.locator("#kanban")).to_be_visible()
    assert (
        page.evaluate("() => Boolean(window.Turbo.session.navigator.currentVisit)")
        is False
    )
    with page.expect_request(lambda request: matches(request.url), timeout=WAIT):
        page.evaluate(REFRESHED)
    expect(page.locator("#kanban")).to_be_visible()
