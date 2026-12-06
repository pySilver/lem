"""Hold the sign of a copy on every copy icon of the board: a click puts the text on the
clipboard and turns the icon into a check mark for about 1.5 seconds, then back into the copy
icon; a copy the browser refuses shows no check mark, also while an earlier one still shows; and
a button that Turbo's cache puts back on Back shows the copy icon, not a check mark with no timer
to end it.

The owner found no sign after a copy on 0.4.25 (the Branch line of a task's panel): the button
kept its copy icon, and the style of the check mark matched no element."""

import time
from typing import TYPE_CHECKING

from playwright.sync_api import expect

from browser.board_ui import GIFT, RECEIPT, visit

if TYPE_CHECKING:
    from playwright.sync_api import Locator, Page

    from browser.conftest import OpenWindow
    from browser.server import Board

# The time the check mark stands, as the copy controller keeps it, less a margin for a slow
# machine: a run under load only makes the time it measures longer.
SHOWN_AT_LEAST = 1.2
CHECK = "svg:has(use[href='#i-check'])"
COPY = "svg:has(use[href='#i-copy'])"
# Each copy icon of the board, by where it stands: the page, the fold that holds it (opened
# first), its button.
RESUME = "button[title='Copy the resume command']"
START = "button[title='Copy the start command']"
PLACES = (
    ("the Branch line", RECEIPT, "", None, "#fact-branch button"),
    ("an artifact's path", RECEIPT, "/artifacts/task.md", None, ".av-meta button"),
    ("a line to type of the ways", GIFT, "", None, ".answer-way button"),
    (
        "a resume command of Waits for you",
        None,
        "/waits",
        f"#parked .bl-item:has({RESUME})",
        RESUME,
    ),
    ("a button of the backlog", None, "/backlog", f".bl-item:has({START})", START),
)
# A clipboard that refuses, and a fallback that answers no or throws; it gives whether the check
# mark stood when the refusal showed, or null when no refusal showed in three seconds.
REFUSE = """([button, fallback]) => new Promise(resolve => {
  setTimeout(() => resolve(null), 3000)
  Object.defineProperty(navigator, 'clipboard', { configurable: true,
    get: () => ({ writeText: async () => { throw new Error('denied') } }) })
  document.execCommand = fallback === 'throws' ? () => { throw new Error('no copy') } : () => false
  const seen = new MutationObserver(() => {
    if (!button.hasAttribute('data-js-copy-failed')) return
    seen.disconnect()
    resolve(button.hasAttribute('data-js-done'))
  })
  seen.observe(button, { attributes: true })
  button.click()
})"""

# The check mark stands when Turbo keeps the page for Back, whatever the machine's speed: the
# controller's timer of 1.5 seconds never fires, and the case reads that the kept page had it.
KEEP_MARK = """() => {
  const real = window.setTimeout
  window.setTimeout = (run, wait, ...rest) => wait === 1500 ? 0 : real(run, wait, ...rest)
  document.addEventListener('turbo:before-cache', () => {
    window.markCached = Boolean(document.querySelector('#fact-branch button[data-js-done]'))
  }, { once: true })
}"""


def marked(button: Locator) -> None:
    """`button` shows the check mark in place of its copy icon."""
    expect(button.locator(CHECK)).to_be_visible()
    expect(button.locator(COPY)).to_be_hidden()


def unmarked(button: Locator) -> None:
    """`button` shows its copy icon and no check mark."""
    expect(button.locator(COPY)).to_be_visible()
    expect(button.locator(CHECK)).to_be_hidden()


def clipboard(page: Page) -> str:
    return page.evaluate("navigator.clipboard.readText()")


def test_each_copy_icon_turns_into_a_check_mark_then_back_into_the_copy_icon(
    board: Board,
    window: OpenWindow,
) -> None:
    context = window()
    context.grant_permissions(["clipboard-read", "clipboard-write"])
    page = context.pages[0]
    for place, slug, tail, fold, selector in PLACES:
        visit(page, board.task(slug, tail) if slug else f"{board.url}{tail}")
        holder = page.locator(fold).first if fold else page
        if fold:
            holder.locator(":scope > summary").click()
        button = holder.locator(selector).first
        unmarked(button)
        words = button.get_attribute("data-copy-text-value")
        clicked = time.monotonic()
        button.click()
        marked(button)
        assert clipboard(page) == words, place
        unmarked(button)
        assert time.monotonic() - clicked >= SHOWN_AT_LEAST, place


def test_a_copy_the_browser_refuses_shows_no_check_mark(
    board: Board,
    window: OpenWindow,
) -> None:
    context = window()
    context.grant_permissions(["clipboard-read", "clipboard-write"])
    page = context.pages[0]
    visit(page, board.task(RECEIPT))
    button = page.locator("#fact-branch button")
    for fallback in ("answers no", "throws"):
        button.click()
        marked(button)
        done_at_refusal = page.evaluate(REFUSE, [button.element_handle(), fallback])
        assert done_at_refusal is False, (fallback, done_at_refusal)
        unmarked(button)
        expect(button.locator(".copy-failed")).to_be_visible()
        visit(page, board.task(RECEIPT))


def test_a_copy_icon_that_back_puts_again_shows_the_copy_icon(
    board: Board,
    window: OpenWindow,
) -> None:
    context = window()
    context.grant_permissions(["clipboard-read", "clipboard-write"])
    page = context.pages[0]
    visit(page, board.task(RECEIPT))
    page.evaluate(KEEP_MARK)
    button = page.locator("#fact-branch button")
    button.click()
    marked(button)
    page.locator("#view-backlog").click()
    expect(page.locator("#stage.v-backlog")).to_be_visible()
    assert page.evaluate("window.markCached") is True
    page.go_back()
    restored = page.locator("#fact-branch button")
    expect(restored).to_be_visible()
    unmarked(restored)
    expect(restored).not_to_have_attribute("data-js-done", "")
