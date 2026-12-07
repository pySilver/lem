"""The line that the board's one act shows after its click (`controllers/agterm.js`, `note`)
stays through every redraw of its part, and goes at one of its ends.

The stream sends a page a `refresh` (or a push of the part that changed: the task's frame, a row
of Waits for you) at any change of the workspace, and Turbo morphs the page into the server's new
draw of it. The server never draws the act's line. The session case of `test_kept.py` found no
line 8 times in 7 of the 14 Shadow CI runs that failed from 2026-12-06 16:53 to 2026-12-07 13:27
UTC: there the page opened just after the act before it (the open of another task's session), its
stream sent a refresh at once, and that refresh rendered after the click's answer, and took the
line away. These cases render the server's own messages after the click, so the order of the two
is fixed: a refresh as the stream sends it, and a push of a part as the server draws it now.

A line stays at a refresh, at a push of its panel or its row, and at a tab of the same task's
panel, also when its button left the head; it goes when another task's panel comes, when its row
leaves, and it does not come back with the page that Back shows after a visit to another view or
to another task's panel.
"""

import json
import re
from typing import TYPE_CHECKING

import pytest
from playwright.sync_api import expect

from browser.board_ui import CART, GIFT, RECEIPT, STREAM_WAIT, WAIT, visit
from browser.chromium import DESKTOP
from browser.test_kept import gone_to, live, row_of
from browser.test_keys import move
from lem.board import listener
from lem.board.acts.going import SWITCHED
from lem.ports.faults import Unanswered

if TYPE_CHECKING:
    from playwright.sync_api import Locator, Page, Route

    from browser.conftest import OpenWindow
    from browser.server import Board

# The stream's refresh as the server sends it (`board/pages/parts.py`, `REFRESH`), rendered in
# the page as the stream controller renders a message; the promise ends when the refresh's
# visit has rendered the page.
REFRESHED = """() => new Promise(done => {
  document.addEventListener('turbo:load', () => done(true), { once: true })
  window.Turbo.renderStreamMessage('<turbo-stream action="refresh"></turbo-stream>')
})"""

# A push of the part `id` as the stream sends it (a Turbo Stream `replace` with
# `method="morph"`), of the server's draw of that part now, read from the page's own address; the
# promise ends at app.js's `turbo:morph` that says `pushed`, when the push has rendered.
PUSHED = """async id => {
  const drawn = await (await fetch(location.href, { cache: 'no-store' })).text()
  const part = new DOMParser().parseFromString(drawn, 'text/html').getElementById(id)
  if (!part) return false
  const rendered = new Promise(done => {
    const heard = ev => {
      if (!ev.detail?.pushed) return
      document.removeEventListener('turbo:morph', heard)
      done(true)
    }
    document.addEventListener('turbo:morph', heard)
  })
  window.Turbo.renderStreamMessage(
    `<turbo-stream action="replace" method="morph" target="${id}"><template>${part.outerHTML}</template></turbo-stream>`)
  return rendered
}"""

# Whether the page that Back shows holds an act's line when it renders, before any refresh of
# the stream: the case reads it at the restore's load.
AT_BACK = """() => {
  window.lineAtBack = null
  document.addEventListener('turbo:load', () => {
    window.lineAtBack = Boolean(document.querySelector('[data-js-note]'))
  }, { once: true })
}"""

# Whether Turbo keeps the page of `address` for Back: the page Back then shows is that copy. The
# case clears what Turbo kept before the visit, so that the copy is the one that visit kept.
KEPT = "address => window.Turbo.session.view.snapshotCache.has(new URL(address))"

FAILED = re.compile(r"^It did not go: \S")
BAD = re.compile(r"\bbad\b")
DOOR_REFUSAL = "The Mac did not answer. Open the session at the Mac."


def header_go(page: Page) -> Locator:
    return page.locator("#p-head .p-acts").get_by_role(
        "button", name="Open the session", exact=True
    )


def head_line(page: Page) -> Locator:
    return page.locator("#p-head [data-js-note]")


def refreshed(page: Page) -> None:
    assert page.evaluate(REFRESHED) is True


def pushed(page: Page, part: str) -> None:
    assert page.evaluate(PUSHED, part) is True, part


def switched_from_the_head(board: Board, page: Page, *, touch: bool = False) -> Locator:
    """The panel of task gift-note, live, after a click on its "Open the session"."""
    visit(page, board.task(GIFT), "#panel")
    live(page)
    gone_to(page, header_go(page), board.task(GIFT, "/session"), touch=touch)
    line = head_line(page)
    expect(line).to_have_text(SWITCHED)
    return line


def test_the_line_of_a_click_stays_when_the_stream_refreshes_the_page(
    board: Board, window: OpenWindow
) -> None:
    page = window(DESKTOP).pages[0]
    page.set_default_timeout(WAIT)
    line = switched_from_the_head(board, page)
    refreshed(page)
    expect(line).to_have_text(SWITCHED)


def test_the_line_stays_through_a_refresh_and_a_later_push_of_the_panel_on_a_phone(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 1's run: at 430x932 in the light theme, the line of "Open the session" stays
    when the stream redraws the panel, and again when a later push redraws it."""
    page = window((430, 932), phone=True).pages[0]
    page.set_default_timeout(WAIT)
    line = switched_from_the_head(board, page, touch=True)
    refreshed(page)
    expect(line).to_have_text(SWITCHED)
    pushed(page, "task")
    expect(line).to_have_text(SWITCHED)
    expect(line).not_to_have_class(BAD)


def test_a_failed_act_s_line_stays_marked_after_a_refresh(
    board: Board, window: OpenWindow, monkeypatch: pytest.MonkeyPatch
) -> None:
    """agterm does not switch to the task's session: the server refuses with why, and the line
    "It did not go:" with that reason, marked as a failure, stays when the stream redraws."""

    def silent(session: str) -> None:
        raise Unanswered("agtermctl", f"no answer for {session}")

    monkeypatch.setattr(board.terminal, "select", silent)
    page = window(DESKTOP).pages[0]
    page.set_default_timeout(WAIT)
    visit(page, board.task(GIFT), "#panel")
    live(page)
    with page.expect_response(
        lambda reply: (
            reply.url == board.task(GIFT, "/session") and reply.request.method == "POST"
        )
    ) as sent:
        header_go(page).click()
    assert not sent.value.ok
    line = head_line(page)
    expect(line).to_have_text(FAILED)
    expect(line).to_contain_text("agterm did not switch to it")
    expect(line).to_have_class(BAD)
    said = line.text_content()
    refreshed(page)
    expect(line).to_have_text(said or "")
    expect(line).to_have_class(BAD)


def test_a_row_s_line_stays_after_a_push_of_the_row_and_has_an_id_no_other_line_has(
    board: Board, window: OpenWindow
) -> None:
    """At the Mac, the verb of gift-note's row in Waits for you: its line stays when a push
    morphs the row, and when the panel of the same task opens beside it; the panel's own line
    has another id."""
    page = window(DESKTOP).pages[0]
    page.set_default_timeout(WAIT)
    visit(page, f"{board.url}/waits", "#waits-list")
    live(page)
    row = row_of(page, GIFT)
    part = row.get_attribute("id")
    assert part
    gone_to(page, row.locator(".wr-verb"), board.task(GIFT, "/session"), touch=False)
    line = row.locator("[data-js-note]")
    expect(line).to_have_text(SWITCHED)
    pushed(page, part)
    expect(line).to_have_text(SWITCHED)
    row.locator(".wr-task").click()
    expect(page.locator("#panel")).to_have_attribute("data-task", GIFT)
    gone_to(page, header_go(page), board.task(GIFT, "/session"), touch=False)
    expect(head_line(page)).to_have_text(SWITCHED)
    expect(line).to_have_text(SWITCHED)
    ids = page.eval_on_selector_all(
        "[data-js-note]", "lines => lines.map(line => line.id)"
    )
    assert len(ids) == 2, ids
    assert len(set(ids)) == 2, ids
    assert all(page.locator(f"[id='{each}']").count() == 1 for each in ids), ids


def test_a_failed_line_of_a_row_seen_through_the_door_stays_after_a_push_of_the_row(
    board: Board, window: OpenWindow, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Through the tailnet door, the row of a task that lacks a session offers "Open a session
    at the Mac" as a button of its own (`.wr-acts`); its failed line stays marked when a push
    morphs the row."""
    monkeypatch.setattr(listener, "at_door", lambda _request: True)
    page = window(DESKTOP).pages[0]
    page.set_default_timeout(WAIT)

    def refused(route: Route) -> None:
        body = json.dumps({"done": False, "said": DOOR_REFUSAL})
        route.fulfill(status=422, content_type="application/json", body=body)

    page.route(board.task(CART, "/session"), refused)
    visit(page, f"{board.url}/waits", "#waits-list")
    row = row_of(page, CART)
    part = row.get_attribute("id")
    assert part
    row.locator(".wr-acts button").click()
    line = row.locator(".wr-acts [data-js-note]")
    expect(line).to_have_text(f"It did not go: {DOOR_REFUSAL}")
    expect(line).to_have_class(BAD)
    pushed(page, part)
    expect(line).to_have_text(f"It did not go: {DOOR_REFUSAL}")
    expect(line).to_have_class(BAD)


def test_the_head_s_line_through_the_door_stays_when_its_button_leaves(
    board: Board, window: OpenWindow, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Through the tailnet door, "Open a session at the Mac" on the panel of a task that lacks
    a session opens it; the server's next draw of the panel has no button, and the line stays
    in the panel's head."""
    monkeypatch.setattr(listener, "at_door", lambda _request: True)
    page = window(DESKTOP).pages[0]
    page.set_default_timeout(WAIT)
    visit(page, board.task(CART), "#panel")
    opened = len(board.terminal.openings)
    button = page.locator("#p-head .p-acts").get_by_role(
        "button", name="Open a session at the Mac", exact=True
    )
    gone_to(page, button, board.task(CART, "/session"), touch=False)
    assert len(board.terminal.openings) == opened + 1
    line = head_line(page)
    expect(line).to_have_text(re.compile(r"\S"))
    said = line.text_content()
    pushed(page, "task")
    expect(page.locator("#p-head button[data-action~='agterm#go']")).to_have_count(0)
    expect(line).to_have_text(said or "")


def test_the_line_stays_through_a_tab_of_the_same_task_s_panel(
    board: Board, window: OpenWindow
) -> None:
    page = window(DESKTOP).pages[0]
    page.set_default_timeout(WAIT)
    line = switched_from_the_head(board, page)
    page.locator("#ptab-criteria").click()
    expect(page.locator("#tb-criteria")).to_be_visible()
    expect(line).to_have_text(SWITCHED)
    expect(page.locator("[data-js-note]")).to_have_count(1)


@pytest.mark.parametrize("push", (False, True), ids=("tab-at-once", "tab-after-a-push"))
def test_the_head_s_line_through_the_door_stays_through_a_tab_when_its_button_leaves(
    board: Board, window: OpenWindow, monkeypatch: pytest.MonkeyPatch, *, push: bool
) -> None:
    """Through the tailnet door, "Open a session at the Mac" on the panel of cart-total-after-
    coupon opens the session, and the server draws no button in the head from then on: the
    line stays in the panel's head through a tab of the same panel, at once or after a push of
    the panel took the button away."""
    monkeypatch.setattr(listener, "at_door", lambda _request: True)
    page = window(DESKTOP).pages[0]
    page.set_default_timeout(WAIT)
    visit(page, board.task(CART), "#panel")
    button = page.locator("#p-head .p-acts").get_by_role(
        "button", name="Open a session at the Mac", exact=True
    )
    gone_to(page, button, board.task(CART, "/session"), touch=False)
    line = head_line(page)
    expect(line).to_have_text(re.compile(r"\S"))
    said = line.text_content()
    if push:
        pushed(page, "task")
    page.locator("#ptab-criteria").click()
    expect(page.locator("#tb-criteria")).to_be_visible()
    expect(page.locator("#p-head button[data-action~='agterm#go']")).to_have_count(0)
    expect(head_line(page)).to_have_text(said or "")
    expect(page.locator("[data-js-note]")).to_have_count(1)


def test_the_line_goes_when_another_task_s_panel_comes(
    board: Board, window: OpenWindow
) -> None:
    page = window(DESKTOP).pages[0]
    page.set_default_timeout(WAIT)
    switched_from_the_head(board, page)
    page.locator(f"#card-{RECEIPT} .tc-link").click()
    expect(page.locator("#panel")).to_have_attribute("data-task", RECEIPT)
    expect(page.locator("[data-js-note]")).to_have_count(0)


def test_the_line_does_not_come_back_with_back_after_another_task_s_panel(
    board: Board, window: OpenWindow
) -> None:
    """A card of another task loads its panel in the task's frame, a visit that Turbo keeps
    the page before it for: Back to gift-note's panel shows no line."""
    page = window(DESKTOP).pages[0]
    page.set_default_timeout(WAIT)
    switched_from_the_head(board, page)
    page.evaluate("() => window.Turbo.session.clearCache()")
    page.locator(f"#card-{RECEIPT} .tc-link").click()
    expect(page.locator("#panel")).to_have_attribute("data-task", RECEIPT)
    expect(page).to_have_url(board.task(RECEIPT))
    page.wait_for_function(KEPT, arg=board.task(GIFT))
    page.evaluate(AT_BACK)
    page.go_back()
    expect(page.locator("#panel")).to_have_attribute("data-task", GIFT)
    page.wait_for_function("window.lineAtBack !== null")
    assert page.evaluate("window.lineAtBack") is False


def test_the_line_goes_when_its_row_leaves(board: Board, window: OpenWindow) -> None:
    page = window(DESKTOP).pages[0]
    page.set_default_timeout(WAIT)
    visit(page, f"{board.url}/waits", "#waits-list")
    live(page)
    row = row_of(page, GIFT)
    gone_to(page, row.locator(".wr-verb"), board.task(GIFT, "/session"), touch=False)
    expect(row.locator("[data-js-note]")).to_have_text(SWITCHED)
    move(board, GIFT, "landed")
    expect(row).to_have_count(0, timeout=STREAM_WAIT)
    expect(page.locator("[data-js-note]")).to_have_count(0)


def test_the_line_does_not_come_back_with_back_after_another_view(
    board: Board, window: OpenWindow
) -> None:
    page = window(DESKTOP).pages[0]
    page.set_default_timeout(WAIT)
    switched_from_the_head(board, page)
    page.locator("#view-backlog").click()
    expect(page.locator("#stage.v-backlog")).to_be_visible()
    page.evaluate(AT_BACK)
    page.go_back()
    expect(page.locator("#panel")).to_have_attribute("data-task", GIFT)
    page.wait_for_function("window.lineAtBack !== null")
    assert page.evaluate("window.lineAtBack") is False
