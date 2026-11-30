"""The sizes of the text the browser draws on every page for the owner, read in the page
(criterion 1 of the board's views, tight like Linear): five sizes or fewer in all, the 13 px body,
the 14 px body of a phone and the 16 px of a field among them; and on a phone each field he types
into is 16 px, so that iOS does not zoom in when he types.

A stylesheet count cannot see a size that a script, an inline style or the browser's own style
of an element sets (`tests/unit/board/pages/test_scale.py` reads the sheets). Two kinds of text
are drawings and stay out of the count (the plan's decision 4): each text inside an `svg` (a
chart or a diagram, inline or open large), which the owner pans and zooms, and a question's
samples (`.hd-sample`), which show a value he picks at that value.
"""

from itertools import product
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from browser.board_ui import GIFT, RECEIPT, STOCK, WAIT, visit
from browser.chromium import DESKTOP, PHONE
from browser.test_cards import open_card, template
from browser.test_kept import SETTLED, THEMES
from browser.test_sheets import APPROVAL, CONFIRM, sheet
from fixtures.board.moments import NOW

if TYPE_CHECKING:
    from collections.abc import Iterator

    from playwright.sync_api import Page

    from browser.conftest import OpenWindow
    from browser.server import Board

ROOT = Path(__file__).resolve().parents[2]
SIZES = 5
BODY, PHONE_BODY, FIELD = 13.0, 14.0, 16.0
# The board's four views and each tab of a task's panel.
PAGES = (
    ("/", "#kanban"),
    ("/waits", "#waits-list"),
    ("/backlog", "#backlog"),
    ("/activity", "#stage"),
    ("/?new=open", "#new-task"),
    (f"/tasks/{RECEIPT}", "#panel"),
    (f"/tasks/{RECEIPT}/criteria", "#panel"),
    (f"/tasks/{RECEIPT}/checks", "#panel"),
    (f"/tasks/{RECEIPT}/timeline", "#panel"),
    (f"/tasks/{RECEIPT}/artifacts", "#panel"),
)
# The size of each text the page draws, by `SIZE: [where, words]` for the first one of each: an
# element's own words, and the words of a field (its value or its placeholder). A text inside an
# `svg` or a question's sample is a drawing, and a text no box shows is no text.
DRAWN = r"""() => {
  const found = {}
  const add = (node, words) => {
    const size = getComputedStyle(node).fontSize
    if (!(size in found)) {
      const place = node.closest('[id]')
      found[size] = [`${place ? '#' + place.id + ' ' : ''}${node.localName}.${node.className}`,
                     words.trim().slice(0, 40)]
    }
  }
  for (const node of document.querySelectorAll('body *')) {
    if (node.ownerSVGElement || node.localName === 'svg' || node.closest('svg, .hd-sample')) continue
    if (!node.getClientRects().length || getComputedStyle(node).visibility === 'hidden') continue
    if (node.matches('input:not([type=hidden], [type=checkbox], [type=radio], [type=range]), textarea, select')) {
      add(node, node.value || node.placeholder || node.localName)
      continue
    }
    const words = [...node.childNodes].filter(child => child.nodeType === 3)
      .map(child => child.textContent).join('')
    if (words.trim()) add(node, words)
  }
  return found
}"""
# Each field the owner types words into that the page shows, as `[where, size]`.
FIELDS = r"""() => [...document.querySelectorAll(
    'input:not([type]), input[type=text], input[type=search], textarea')]
  .filter(node => node.getClientRects().length && getComputedStyle(node).visibility !== 'hidden')
  .map(node => [`${node.closest('[id]')?.id} ${node.localName}[name=${node.name}]`,
                parseFloat(getComputedStyle(node).fontSize)])"""


def pages_of(board: Board, page: Page, card: str) -> Iterator[str]:
    """Open each page for the owner and give its name: the board's views and the tabs of a
    task's panel, a question page and the hand-over page."""
    for tail, ready in PAGES:
        visit(page, f"{board.url}{tail}", ready)
        yield tail
    open_card(page, board, card)
    yield "a question page"
    page.goto((ROOT / "skills/lem/assets/handover.html").as_uri())
    yield "handover.html"


def test_every_page_for_the_owner_draws_five_text_sizes_or_fewer(
    board: Board, window: OpenWindow
) -> None:
    sizes: dict[float, tuple[str, str, str]] = {}
    card = template(board, "pick")[0]
    for theme, screen in product(THEMES, (DESKTOP, PHONE)):
        page = window(screen, phone=screen == PHONE, dark=theme == "dark").pages[0]
        page.set_default_timeout(WAIT)
        page.clock.set_fixed_time(NOW)
        for name in pages_of(board, page, card):
            page.wait_for_function(SETTLED)
            for size, (where, words) in page.evaluate(DRAWN).items():
                sizes.setdefault(float(size.removesuffix("px")), (name, where, words))
        page.context.close()
    shown = dict(sorted(sizes.items()))
    assert len(shown) <= SIZES, shown
    assert {BODY, PHONE_BODY, FIELD} <= shown.keys(), shown


def phone_fields(board: Board, page: Page) -> Iterator[str]:
    """Open each place of the phone that has a field to type into, and give its name."""
    for tail, ready in (
        ("/waits", "#waits-list"),
        ("/backlog", "#backlog"),
        ("/?new=open", "#new-task"),
    ):
        visit(page, f"{board.url}{tail}", ready)
        yield tail
    visit(page, f"{board.url}/", "#kanban")
    page.locator("[data-search-open]:visible").first.tap()
    page.locator("#search-list").wait_for()
    yield "the search"
    for slug, tail, selector in (
        (GIFT, "/park", CONFIRM),
        (GIFT, "/drop", CONFIRM),
        (STOCK, "/criteria", APPROVAL),
    ):
        visit(page, board.task(slug, tail), selector)
        sheet(page, selector)
        yield f"{slug}{tail}"
    open_card(page, board, template(board, "pick")[0])
    yield "a question page"


@pytest.mark.parametrize("theme", THEMES)
def test_each_field_the_owner_types_into_on_a_phone_is_16_px(
    board: Board, window: OpenWindow, theme: str
) -> None:
    page = window(PHONE, phone=True, dark=theme == "dark").pages[0]
    page.set_default_timeout(WAIT)
    page.clock.set_fixed_time(NOW)
    found: dict[str, float] = {}
    for name in phone_fields(board, page):
        shown = page.evaluate(FIELDS)
        assert shown, f"{name} shows no field to type into"
        found |= {f"{name}: {where}": size for where, size in shown}
    other = {where: size for where, size in found.items() if size != FIELD}
    assert not other, other
