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
from pathlib import Path
from typing import TYPE_CHECKING

from playwright.sync_api import expect

from browser.board_ui import RECEIPT, WAIT, visit
from browser.chromium import PHONE
from fixtures.board.moments import NOW

if TYPE_CHECKING:
    from collections.abc import Iterator

    from playwright.sync_api import Page

    from browser.conftest import OpenWindow
    from browser.server import Board

TODAY = Path(__file__).parent / "today"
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


# A page is settled when each text the board draws in the browser is drawn: every markdown block,
# every chart.
SETTLED = """() => document.fonts.status === 'loaded' &&
  [...document.querySelectorAll('[data-controller~=markdown]')]
    .every(block => block.querySelector(':scope > .md-out')) &&
  [...document.querySelectorAll('.chart[data-src]')]
    .every(chart => chart.dataset.drawn && chart.dataset.drawn !== 'loading')"""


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
