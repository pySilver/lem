"""Hold the sidebar folded to its rail (task board-quirks-copy-mark-and-spacing, criteria 5 and
6): the arrow at its foot has the same space on its left and its right, the Lem logo has 8 px or
more below it before the first icon, and the count on an icon is a small filled pill over the
icon's top-right corner that does not move the icon, its number in smaller type than the 11 px of
every other count, with "99+" inside the pill. In light and in dark.

On 0.4.25 the owner saw the arrow off the rail's middle (image #29), the logo on the first icon's
box (image #30), and "73" in an outlined pill the color of the page (image #31)."""

from typing import TYPE_CHECKING

import pytest
from playwright.sync_api import expect

from browser.board_ui import box, visit
from browser.chromium import DESKTOP

if TYPE_CHECKING:
    from playwright.sync_api import Locator, Page

    from browser.conftest import OpenWindow
    from browser.server import Board

NEAR = 1
LOGO_ROOM = 8
# The smallest of lem.css's five text sizes, which a count's number on the rail stays under.
SMALLEST = 11
PILL_HEIGHT = 14
# Text and marks the owner reads apart from what lies under them (WCAG's 3:1 for a mark).
FILLED = 3
# The edges of the painted glyph of the rail's arrow, and the inner edges of the rail.
EDGES = """() => {
  const side = document.querySelector('#side')
  const rail = side.getBoundingClientRect()
  const glyph = document.querySelector('#side-fold svg.ic use').getBoundingClientRect()
  return [glyph.left - rail.left, rail.left + side.clientWidth - glyph.right]
}"""
# The contrast of the two colors, each as the browser paints it (a canvas reads any form of a
# color, `color-mix` too).
CONTRAST = """([one, two]) => {
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = 1
  const pen = canvas.getContext('2d', { willReadFrequently: true })
  const light = color => {
    pen.clearRect(0, 0, 1, 1)
    pen.fillStyle = color
    pen.fillRect(0, 0, 1, 1)
    const rgb = [...pen.getImageData(0, 0, 1, 1).data].slice(0, 3).map(part => {
      const c = part / 255
      return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4
    })
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]
  }
  const [a, b] = [light(one), light(two)].sort((x, y) => y - x)
  return (a + 0.05) / (b + 0.05)
}"""


# The box of the painted number of a pill, and whether the number fits inside the pill.
NUMBER = """pill => {
  const range = document.createRange()
  range.selectNodeContents(pill)
  const { x, y, width, height } = range.getBoundingClientRect()
  return [[x, y, width, height], pill.scrollWidth <= pill.clientWidth]
}"""


def railed(window: OpenWindow, board: Board, *, dark: bool) -> Page:
    page = window(DESKTOP, dark=dark).pages[0]
    visit(page, f"{board.url}/", "#kanban")
    page.locator("#side-fold").click()
    expect(page.locator("#shell.railed")).to_be_visible()
    page.wait_for_function(
        "() => document.querySelector('#side').getBoundingClientRect().width === 56"
    )
    return page


def background(part: Locator) -> str:
    return part.evaluate("part => getComputedStyle(part).backgroundColor")


@pytest.mark.parametrize("dark", (False, True), ids=("light", "dark"))
def test_the_rails_arrow_has_even_space_and_the_logo_room_below_it(
    board: Board, window: OpenWindow, *, dark: bool
) -> None:
    page = railed(window, board, dark=dark)
    left, right = page.evaluate(EDGES)
    assert abs(left - right) <= NEAR, (left, right)
    logo = box(page.locator("#brand .mark"))
    first = box(page.locator("#rail .rbtn").first)
    assert first[1] - (logo[1] + logo[3]) >= LOGO_ROOM - NEAR, (logo, first)


@pytest.mark.parametrize("dark", (False, True), ids=("light", "dark"))
def test_a_count_is_a_filled_pill_over_its_icons_top_right_corner(
    board: Board, window: OpenWindow, *, dark: bool
) -> None:
    page = railed(window, board, dark=dark)
    side = background(page.locator("#side"))
    counted = page.locator("#rail .rbtn:has(em)")
    expect(counted.first).to_be_visible()
    for index in range(counted.count()):
        button = counted.nth(index)
        pill = button.locator("em")
        icon = button.locator("svg.ic")
        x, y, width, height = box(pill)
        i_x, i_y, i_width, i_height = box(icon)
        corner = (i_x + i_width, i_y)
        assert x < corner[0] < x + width, (index, (x, width), corner)
        assert y < corner[1] < y + height, (index, (y, height), corner)
        assert height < i_height + NEAR, (index, height, i_height)
        b_x, b_y, b_width, b_height = box(button)
        assert abs(i_x + i_width / 2 - (b_x + b_width / 2)) <= NEAR, index
        assert abs(i_y + i_height / 2 - (b_y + b_height / 2)) <= NEAR, index
        filled = page.evaluate(CONTRAST, [background(pill), side])
        assert filled >= FILLED, (index, filled)
        words = page.evaluate(
            CONTRAST,
            [pill.evaluate("part => getComputedStyle(part).color"), background(pill)],
        )
        assert words >= FILLED, (index, words)


@pytest.mark.parametrize("dark", (False, True), ids=("light", "dark"))
def test_a_counts_number_is_in_smaller_type_and_99_plus_fits_its_pill(
    board: Board, window: OpenWindow, *, dark: bool
) -> None:
    page = railed(window, board, dark=dark)
    counted = page.locator("#rail .rbtn:has(em)")
    expect(counted.first).to_be_visible()
    for index in range(counted.count()):
        pill = counted.nth(index).locator("em")
        size = pill.evaluate("part => parseFloat(getComputedStyle(part).fontSize)")
        assert size < SMALLEST, (index, size)
    button = counted.first
    icon = button.locator("svg.ic")
    before = box(icon)
    pill = button.locator("em")
    pill.evaluate("part => { part.textContent = '99+' }")
    x, y, width, height = box(pill)
    assert abs(height - PILL_HEIGHT) <= NEAR, height
    (n_x, n_y, n_width, n_height), fits = pill.evaluate(NUMBER)
    assert fits, (x, width, n_x, n_width)
    assert x <= n_x and n_x + n_width <= x + width, ((x, width), (n_x, n_width))
    assert abs(n_y + n_height / 2 - (y + height / 2)) <= NEAR, (
        (y, height),
        (n_y, n_height),
    )
    after = box(icon)
    assert after == before, (before, after)
    i_x, i_y, i_width, _ = after
    assert x < i_x + i_width < x + width, ((x, width), i_x + i_width)
    assert y < i_y < y + height, ((y, height), i_y)
