"""Hold the room of the board, measured on its look of 2026-11-27 (commit 3aabb543): how many
cards and items a computer's screen of the long list shows whole, with no text cut; and how large
each thing the owner taps on the phone is. Beside them, the pictures of the board for a restyle's
report.

The measures pass on that commit by design: they guard what must not get worse (criteria 4 and 5
of the board's views, tight like Linear), and are no criterion's test line. The rows of the
heads of the Backlog's groups came later, with the groups that fold (task
board-quirks-copy-mark-and-spacing): 44 px tall on the phone, as the heads of the groups in a
task's panel. Run

`BOARD_SHOTS=FOLDER BOARD_SHOTS_SIDE=before .venv/bin/python -I -B tests --level browser
tests/browser/test_room.py`

to write the pictures, `FOLDER/NAME-before.png`, or with `after` once the look changed: the same
views, sizes and data, named as the board's pairs of pictures (`SIDE` of
`lem.model.task.media`). Without `BOARD_SHOTS` the case writes them into its temporary
folder, so that the suite keeps the picture maker working.
"""

import json
import os
from itertools import product
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from playwright.sync_api import expect

from browser.board_ui import RECEIPT, WAIT, visit
from browser.chromium import DESKTOP, PHONE, dimensions
from browser.server import serve
from browser.test_kept import SETTLED, THEMES
from fixtures.board import long_list
from fixtures.board.moments import NOW

if TYPE_CHECKING:
    from collections.abc import Iterator

    from playwright.sync_api import Page

    from browser.conftest import OpenWindow
    from browser.server import Board

ROOT = Path(__file__).resolve().parents[2]
TODAY = Path(__file__).parent / "today"
# What the long list showed whole at 1440×900 on 2026-11-27 (commit 3aabb543): the cards of the
# column Building, and the items of the Backlog view, each closed as the view opens.
CARDS_WHOLE = 4
ITEMS_WHOLE = 10
# The parts every row of the long list has, which a whole row shows inside its box and uncut.
CARD_PARTS = (".tc-title", ".tc-ask", ".tc-line", ".tc-time", ".tc-chips .tag")
ITEM_PARTS = (".bl-title", ".bl-side .tag", ".bl-where")
# Each row of `selector` with its parts `parts`: its id; whether it is whole (its box inside the
# box its clipping ancestors and the window leave visible, each part there and inside it, its
# actor bar when it is a card, and nothing of it cut); and what of it is cut. A text is cut when a
# box that clips it (an overflow, an ellipsis, a clamp of lines) holds more than it shows, or when
# a line of it lies outside its row.
ROWS = r"""([selector, parts, bar]) => {
  const inside = (box, frame) => box.top >= frame.top - 0.5 && box.left >= frame.left - 0.5 &&
    box.bottom <= frame.bottom + 0.5 && box.right <= frame.right + 0.5
  const visible = node => {
    let frame = {top: 0, left: 0, bottom: innerHeight, right: innerWidth}
    for (let up = node.parentElement; up; up = up.parentElement) {
      const style = getComputedStyle(up)
      if (style.overflowX === 'visible' && style.overflowY === 'visible') continue
      const box = up.getBoundingClientRect()
      const top = box.top + up.clientTop
      const left = box.left + up.clientLeft
      frame = {top: Math.max(frame.top, top), left: Math.max(frame.left, left),
               bottom: Math.min(frame.bottom, top + up.clientHeight),
               right: Math.min(frame.right, left + up.clientWidth)}
    }
    return frame
  }
  const named = node => `${node.localName}.${(node.getAttribute('class') || '').trim().split(/\s+/).join('.')}`
  const cut = row => {
    const frame = row.getBoundingClientRect()
    const found = []
    for (const node of [row, ...row.querySelectorAll('*')]) {
      if (node.ownerSVGElement || !node.getClientRects().length) continue
      const style = getComputedStyle(node)
      const clips = style.overflowX !== 'visible' || style.overflowY !== 'visible' ||
        style.textOverflow === 'ellipsis' || style.webkitLineClamp !== 'none'
      if (clips && (node.scrollWidth > node.clientWidth + 1 || node.scrollHeight > node.clientHeight + 1)) {
        found.push(`${named(node)} hides part of its text`)
      }
      for (const child of node.childNodes) {
        if (child.nodeType !== 3 || !child.textContent.trim()) continue
        const range = document.createRange()
        range.selectNodeContents(child)
        if ([...range.getClientRects()].some(line => !inside(line, frame))) {
          found.push(`${named(node)} runs out of its row`)
        }
      }
    }
    return found
  }
  return [...document.querySelectorAll(selector)].map(row => {
    const box = row.getBoundingClientRect()
    const missing = parts.filter(part => {
      const found = row.querySelector(part)
      return !found || !found.getClientRects().length || !inside(found.getBoundingClientRect(), box)
    })
    if (bar && !getComputedStyle(row).boxShadow.includes('inset')) missing.push('the actor bar')
    const problems = cut(row)
    return {id: row.closest("[id]")?.id, whole: inside(box, visible(row)) && !missing.length && !problems.length,
            missing, cut: problems}
  })
}"""
# Every element the owner taps that a page shows, found by its role, as
# `[anchor, element, label, width, height]`: the id of the nearest element that has one, its tag,
# its name (its label, title or words, at most 48 characters), and its box. A link that is a run of text (`display:
# inline`) is a word of a sentence, not a button or a row. A link whose `::after` covers its
# positioned ancestor (a card's title) takes that ancestor's box, which is what a tap meets.
TAPS = r"""() => {
  const roles = 'a[href], button, summary, [role=tab], [role=button], input:not([type=hidden]), textarea, select'
  const anchor = node => {
    for (let up = node; up; up = up.parentElement) if (up.id) return up.id
    return ''
  }
  const label = node => (node.getAttribute('aria-label') || node.getAttribute('title') ||
    node.textContent.trim() || node.getAttribute('name') || node.getAttribute('placeholder') ||
    '').replace(/\s+/g, ' ').trim().slice(0, 48)
  const covered = node => {
    const after = getComputedStyle(node, '::after')
    const whole = ['top', 'right', 'bottom', 'left'].every(side => after[side] === '0px')
    return after.content !== 'none' && after.position === 'absolute' && whole && node.offsetParent
  }
  return [...document.querySelectorAll(roles)].filter(node => {
    if (node.ownerSVGElement || !node.getClientRects().length) return false
    const style = getComputedStyle(node)
    return style.visibility !== 'hidden' && style.display !== 'inline'
  }).map(node => {
    const box = (covered(node) ? node.offsetParent : node).getBoundingClientRect()
    return [anchor(node), node.localName, label(node), Math.round(box.width * 10) / 10,
            Math.round(box.height * 10) / 10]
  })
}"""
# Every group of the Backlog view open, as the owner opens each by its head on the phone: the
# groups fold, and a folded group's items are still things the owner taps (task
# board-quirks-copy-mark-and-spacing, criterion 12). It sets `open` and clicks nothing, so the
# cookie keeps no group; on a page with no groups it does nothing.
GROUPS_OPEN = (
    "() => document.querySelectorAll('#bl-groups details.bl-group')"
    ".forEach(group => { group.open = true })"
)
# A box keeps its size within half a pixel of today's, so that a rounding of the layout is no loss.
SLACK = 0.5
# The largest least height the board gives a thing to tap on the phone (`.sr`, `min-height: 48px`
# in board.css on 2026-11-27). A box larger than this today is as large as its content makes it (a
# card, a row of words), which a tighter look makes smaller on purpose; it keeps this much at least.
LEAST = 48


@pytest.fixture
def long_board(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Board]:
    """The long list on the board, each task's session running."""
    with serve(tmp_path, monkeypatch, long_list.lay) as running:
        running.terminal.panes.update(long_list.panes(running.checkout))
        yield running


def rows_of(
    page: Page, selector: str, parts: tuple[str, ...], *, bar: bool
) -> list[dict]:
    page.wait_for_function(SETTLED)
    return page.evaluate(ROWS, [selector, list(parts), bar])


def test_the_long_list_shows_as_many_cards_and_items_whole_as_today_and_cuts_no_text(
    long_board: Board, window: OpenWindow
) -> None:
    page = window().pages[0]
    page.set_default_timeout(WAIT)
    page.clock.set_fixed_time(NOW)
    visit(page, f"{long_board.url}/", "#kanban")
    cards = rows_of(page, "#col-build article.tc", CARD_PARTS, bar=True)
    assert len(cards) == long_list.CARDS
    visit(page, f"{long_board.url}/backlog", "#backlog")
    # the long list's items are all of Later, which opens folded on a device where the owner
    # never opened it (task board-quirks-copy-mark-and-spacing, criterion 12)
    page.locator("#group-later > summary").click()
    items = rows_of(page, "#bl-groups details.bl-item > summary", ITEM_PARTS, bar=False)
    assert len(items) == len(long_list.ITEMS)
    for row in (*cards, *items):
        assert not row["missing"], row
        assert not row["cut"], row
    assert sum(row["whole"] for row in cards) >= CARDS_WHOLE, cards
    assert sum(row["whole"] for row in items) >= ITEMS_WHOLE, items


def phone_scenes(board: Board, page: Page) -> Iterator[str]:
    """Open each scene of the phone whose taps are measured, and give its name: each view, the
    drawer, the search, an item of the backlog open, and a task's panel."""
    for scene, tail, ready in (
        ("tasks", "/", "#kanban"),
        ("waits", "/waits", "#waits-list"),
        ("backlog", "/backlog", "#backlog"),
        ("activity", "/activity", "#stage"),
        ("panel", f"/tasks/{RECEIPT}", "#panel"),
    ):
        visit(page, f"{board.url}{tail}", ready)
        page.evaluate(GROUPS_OPEN)
        yield scene
    visit(page, f"{board.url}/", "#kanban")
    page.locator('[data-action="drawer#open"]').tap()
    expect(page.locator("#shell")).to_have_attribute("data-js-drawer", "")
    yield "drawer"
    visit(page, f"{board.url}/", "#kanban")
    page.locator("[data-search-open]:visible").first.tap()
    expect(page.locator("#search-list")).to_be_visible()
    yield "search"
    visit(page, f"{board.url}/backlog", "#backlog")
    page.evaluate(GROUPS_OPEN)
    item = page.locator("#item-invoice-footer-wraps")
    item.locator("summary").tap()
    expect(item.get_by_role("button", name="Copy start command")).to_be_visible()
    yield "backlog-item"


def taps_of(board: Board, window: OpenWindow) -> dict[str, tuple[float, float]]:
    """The size of each thing the owner taps on a phone of 390×844, by `SCENE|ANCHOR|ELEMENT|
    LABEL`: the smallest width and height, where one place has several."""
    page = window(PHONE, phone=True).pages[0]
    page.set_default_timeout(WAIT)
    page.clock.set_fixed_time(NOW)
    found: dict[str, tuple[float, float]] = {}
    for scene in phone_scenes(board, page):
        page.wait_for_function(SETTLED)
        for anchor, element, label, width, height in page.evaluate(TAPS):
            key = f"{scene}|{anchor}|{element}|{label}"
            old = found.get(key, (width, height))
            found[key] = (min(width, old[0]), min(height, old[1]))
    return found


def test_each_thing_the_owner_taps_on_the_phone_keeps_today_s_size(
    board: Board, window: OpenWindow
) -> None:
    today = {
        key: tuple(size)
        for key, size in json.loads((TODAY / "taps.json").read_text("utf-8")).items()
    }
    found = taps_of(board, window)
    gone = sorted(today.keys() - found.keys())
    assert not gone, (
        "These things to tap of 2026-11-27 are not on the page. When the change removed one "
        "on purpose, remove its line from tests/browser/today/taps.json and say why in the "
        f"commit: {gone}"
    )
    smaller = {
        key: (today[key], found[key])
        for key in sorted(today)
        if any(
            now < min(then, LEAST) - SLACK
            for now, then in zip(found[key], today[key], strict=True)
        )
    }
    assert not smaller, f"These things to tap got smaller (today, now): {smaller}"


# The pictures of a restyle's report: each view and a task's panel at the computer's width and the
# phone's, the long list's two lists and the hand-over page, in light and dark.
SHOTS = (
    ("tasks", "/", "#kanban"),
    ("waits", "/waits", "#waits-list"),
    ("backlog", "/backlog", "#backlog"),
    ("activity", "/activity", "#stage"),
    ("panel", f"/tasks/{RECEIPT}", "#panel"),
)
# The long list's two lists, at the computer's width only.
LONG = (("long-tasks", "/", "#kanban"), ("long-backlog", "/backlog", "#backlog"))
SIDES = ("before", "after")


def shot(page: Page, folder: Path, name: str, screen: tuple[int, int]) -> None:
    page.wait_for_function(SETTLED)
    taken = page.screenshot(path=folder / name, animations="disabled")
    assert dimensions(taken) == (screen[0] * 2, screen[1] * 2)


def shots_of(
    window: OpenWindow, folder: Path, side: str, board: Board, *, long: bool = False
) -> None:
    """The pictures of `board` in each theme: the afternoon's views at both widths and the
    hand-over page; or the long list's two lists at the computer's width."""
    screens = (DESKTOP,) if long else (DESKTOP, PHONE)
    for theme, screen in product(THEMES, screens):
        page = window(
            screen, phone=screen == PHONE, dark=theme == "dark", scale=2
        ).pages[0]
        page.set_default_timeout(WAIT)
        page.clock.set_fixed_time(NOW)
        width = screen[0]
        for name, tail, ready in LONG if long else SHOTS:
            visit(page, f"{board.url}{tail}", ready)
            shot(page, folder, f"{name}-{theme}-{width}-{side}.png", screen)
        if not long:
            page.goto((ROOT / "skills/lem/assets/handover.html").as_uri())
            shot(page, folder, f"handover-{theme}-{width}-{side}.png", screen)
        page.context.close()


def test_the_pictures_of_a_restyle_show_each_view_at_both_widths_in_light_and_dark(
    board: Board, window: OpenWindow, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    named = os.environ.get("BOARD_SHOTS")
    folder = Path(named) if named else tmp_path / "shots"
    side = os.environ.get("BOARD_SHOTS_SIDE") if named else "after"
    assert side in SIDES, f"BOARD_SHOTS_SIDE is {side!r}: say before or after"
    folder.mkdir(parents=True, exist_ok=True)
    shots_of(window, folder, side, board)
    # The long list's server comes second: it binds the ports of the app for the rest of the case.
    with serve(tmp_path / "long", monkeypatch, long_list.lay) as crowded:
        crowded.terminal.panes.update(long_list.panes(crowded.checkout))
        shots_of(window, folder, side, crowded, long=True)
