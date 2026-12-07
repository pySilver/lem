"""The line that the board's one act shows after its click (`controllers/agterm.js`, `note`) stays
on the page when the stream renders the page again.

The stream sends a page a `refresh` (or a push of the task's frame) at any change of the
workspace, and Turbo morphs the page into the server's new draw of it. The server never draws the
act's line, so a morph that comes after the click's answer takes it away. The session case of
`test_kept.py` found no line 8 times in 7 of the 14 Shadow CI runs that failed from 2026-12-06
16:53 to 2026-12-07 13:27 UTC: there the page opened just after the act before it (the open of
another task's session), its stream sent a refresh at once, and that refresh rendered after the
click's answer. This case renders the server's own refresh message after the click, so the order
of the two is fixed.
"""

from typing import TYPE_CHECKING

from playwright.sync_api import expect

from browser.board_ui import GIFT, WAIT, visit
from browser.chromium import DESKTOP
from browser.test_kept import gone_to, live
from lem.board.acts.going import SWITCHED

if TYPE_CHECKING:
    from browser.conftest import OpenWindow
    from browser.server import Board

# The stream's refresh as the server sends it (`board/pages/parts.py`, `REFRESH`), rendered in
# the page as the stream controller renders a message; the promise ends when the refresh's
# visit has rendered the page.
REFRESHED = """() => new Promise(done => {
  document.addEventListener('turbo:load', () => done(true), { once: true })
  window.Turbo.renderStreamMessage('<turbo-stream action="refresh"></turbo-stream>')
})"""


def test_the_line_of_a_click_stays_when_the_stream_refreshes_the_page(
    board: Board, window: OpenWindow
) -> None:
    page = window(DESKTOP).pages[0]
    page.set_default_timeout(WAIT)
    visit(page, board.task(GIFT), "#panel")
    live(page)
    header = page.locator("#p-head .p-acts").get_by_role(
        "button", name="Open the session", exact=True
    )
    gone_to(page, header, board.task(GIFT, "/session"), touch=False)
    note = page.locator("#p-head .p-acts [data-js-note]")
    expect(note).to_have_text(SWITCHED)
    assert page.evaluate(REFRESHED) is True
    expect(note).to_have_text(SWITCHED, timeout=1000)
