"""A task's explainer pages in the browser (criterion 7 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`): a click on a row of the list Explainers
opens the page over the whole window, its way back opens the task's panel again, and "Copy path"
puts the page's absolute path on the clipboard on a page that has no `navigator.clipboard`, as
the board served over plain HTTP through the tailnet's door has none."""

from typing import TYPE_CHECKING

import pytest
from playwright.sync_api import expect

from browser import chromium
from browser.board_ui import GIFT, visit

if TYPE_CHECKING:
    from browser.conftest import OpenWindow
    from browser.server import Board

PAGE = "<!doctype html><html><head><title>The criteria</title></head><body><h1>Criteria 1</h1></body></html>"
# The page loses its clipboard, as one served over plain HTTP has none; the test keeps the real
# one to read what the copy put there.
NO_CLIPBOARD = """() => {
  window.realClipboard = navigator.clipboard
  Object.defineProperty(navigator, 'clipboard', { configurable: true, get: () => undefined })
}"""


@pytest.mark.parametrize(
    "screen", (chromium.DESKTOP, chromium.PHONE), ids=("desktop", "phone")
)
def test_criterion_7_a_row_opens_its_page_over_the_window_and_copy_path_works_with_no_clipboard(
    board: Board,
    window: OpenWindow,
    screen: tuple[int, int],
) -> None:
    folder = board.state / "tasks" / GIFT / "explainer"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "criteria-1.html").write_text(PAGE, encoding="utf-8")
    context = window(screen, phone=screen == chromium.PHONE)
    context.grant_permissions(["clipboard-read", "clipboard-write"])
    page = context.pages[0]
    visit(page, board.task(GIFT))
    page.locator("#explainers .ex-open").first.click()
    frame = page.locator(".ex-frame")
    expect(frame).to_be_visible()
    expect(page.frame_locator(".ex-frame").locator("h1")).to_have_text("Criteria 1")
    width, height = screen
    shown = frame.bounding_box()
    assert shown is not None
    assert shown["width"] == width
    assert shown["height"] > height / 2
    assert page.evaluate("document.documentElement.scrollWidth") <= width
    page.evaluate(NO_CLIPBOARD)
    button = page.locator(".ex-acts .copy")
    button.click()
    expect(button).to_have_attribute("data-js-done", "")
    copied = page.evaluate("window.realClipboard.readText()")
    assert copied == str(folder / "criteria-1.html")
    page.locator(".ex-back").click()
    expect(page.locator("#explainers")).to_be_visible()
