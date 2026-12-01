"""Hold what a restyle of the board must keep, measured on its look of 2026-11-27 (commit
3aabb543): every act and way in of the owner's, at three phone widths, a tablet and a computer, in
light and dark; and the contrast of each mark in one of the six hues against what lies under it.

Both pass on that commit by design: they guard what must not get worse (criteria 6 and 8 of the
board's views, tight like Linear), and are no criterion's test line. The board is a view, "only
the presentation layer" (the owner's ruling of 2026-12-01): its one act is the click that goes to
a task's session.
"""

import json
import re
from itertools import product
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from playwright.sync_api import expect

from browser.board_ui import CART, GIFT, RECEIPT, STREAM_WAIT, WAIT, visit
from browser.chromium import DESKTOP, PHONE
from fixtures.board.moments import NOW

if TYPE_CHECKING:
    from playwright.sync_api import Locator, Page

    from browser.conftest import OpenWindow
    from browser.server import Board

TODAY = Path(__file__).parent / "today"
# The widths of criterion 6: three phones, a tablet and the computer.
SCREENS = ((375, 812), PHONE, (430, 932), (820, 1180), DESKTOP)
THEMES = ("light", "dark")
# The view each key opens, by the id of its link in the sidebar.
KEYS = (("w", "waits"), ("b", "backlog"), ("a", "activity"), ("t", "tasks"))
# A page is settled when each text the board draws in the browser is drawn: every markdown block,
# every chart.
SETTLED = """() => document.fonts.status === 'loaded' &&
  [...document.querySelectorAll('[data-controller~=markdown]')]
    .every(block => block.querySelector(':scope > .md-out')) &&
  [...document.querySelectorAll('.chart[data-src]')]
    .every(chart => chart.dataset.drawn && chart.dataset.drawn !== 'loading')"""


def press(control: Locator, *, touch: bool) -> None:
    """Tap on a touch screen, click elsewhere."""
    if touch:
        control.tap()
    else:
        control.click()


def live(page: Page) -> None:
    """Wait until the page's stream is live, so that its first refresh does not cancel a press
    that loads a part of the page."""
    expect(page.locator("#status .st-live")).to_contain_text(
        "live", timeout=STREAM_WAIT
    )


def row_of(page: Page, slug: str) -> Locator:
    return page.locator(f"#waits-list article.wrow[data-task='{slug}']")


def gone_to(page: Page, control: Locator, to: str, *, touch: bool) -> None:
    """A press of `control` posts to the task's `/session`, and the board says it was done."""
    expect(control).to_be_visible()
    with page.expect_response(
        lambda reply: reply.url == to and reply.request.method == "POST"
    ) as sent:
        press(control, touch=touch)
    assert sent.value.ok
    assert sent.value.json()["done"] is True


def session_acts(board: Board, page: Page, *, touch: bool) -> None:
    """The click of a row that opens the session a task lacks, and the header's "Open the
    session" of a task whose session runs, whose answer's line shows after it."""
    visit(page, f"{board.url}/waits", "#waits-list")
    live(page)
    opened = len(board.terminal.openings)
    verb = row_of(page, CART).locator(".wr-verb")
    gone_to(page, verb, board.task(CART, "/session"), touch=touch)
    assert len(board.terminal.openings) == opened + 1
    visit(page, board.task(GIFT), "#panel")
    live(page)
    header = page.locator("#p-head .p-acts").get_by_role(
        "button", name="Open the session", exact=True
    )
    gone_to(page, header, board.task(GIFT, "/session"), touch=touch)
    note = page.locator("#p-head .p-acts [data-js-note]")
    expect(note).to_have_text(re.compile(r"\S"))
    expect(note).not_to_have_class(re.compile(r"\bbad\b"))


def a_task_from_its_row(board: Board, page: Page, *, touch: bool) -> None:
    """The way in to a task from its row of what waits: its name opens its panel."""
    visit(page, f"{board.url}/waits", "#waits-list")
    live(page)
    press(row_of(page, GIFT).locator(".wr-task"), touch=touch)
    expect(page.locator("#panel")).to_have_attribute("data-task", GIFT, timeout=WAIT)


@pytest.mark.parametrize(
    ("screen", "theme"),
    list(product(SCREENS, THEMES)),
    ids=lambda value: value if isinstance(value, str) else "x".join(map(str, value)),
)
def test_every_act_and_way_in_works_at_each_width_in_light_and_dark(
    board: Board, window: OpenWindow, screen: tuple[int, int], theme: str
) -> None:
    touch = screen != DESKTOP
    page = window(screen, phone=touch, dark=theme == "dark").pages[0]
    page.set_default_timeout(WAIT)
    visit(page, f"{board.url}/")
    for key, view in KEYS:
        page.keyboard.press(key)
        expect(page.locator(f"#view-{view}")).to_have_attribute(
            "aria-current", "true", timeout=WAIT
        )
    a_task_from_its_row(board, page, touch=touch)
    session_acts(board, page, touch=touch)


# Each mark of the page in one of the six hues, as `[anchor, kind, label, contrast]`: its place
# (the id of the nearest element that has one), its kind (the text in a hue, an icon, a fill such
# as a dot, a border, the bar of an inset shadow, a ring of an outer one), its words or classes,
# and its contrast against what lies under it, floored to two places. A color is a hue's when it
# keeps a chroma of 40 or more as it shows (over what lies under it): a tint of a hue is a surface,
# and the palette's grays stay under 10. Under an inset bar and a text lies the element's own
# background; under a fill, a border, a ring and an icon lies its parent's.
MARKS = r"""() => {
  const parsed = text => {
    const srgb = text.match(/color\(srgb ([^)]+)\)/)
    if (srgb) {
      const parts = srgb[1].split(/[ /]+/).filter(Boolean).map(Number)
      return [parts[0] * 255, parts[1] * 255, parts[2] * 255, parts.length > 3 ? parts[3] : 1]
    }
    const rgb = text.match(/rgba?\(([^)]+)\)/)
    if (!rgb) return null
    const parts = rgb[1].split(/[ ,/]+/).filter(Boolean).map(Number)
    return [parts[0], parts[1], parts[2], parts.length > 3 ? parts[3] : 1]
  }
  const over = (top, under) => [0, 1, 2].map(i => top[i] * top[3] + under[i] * (1 - top[3])).concat([1])
  const chroma = color => Math.max(...color.slice(0, 3)) - Math.min(...color.slice(0, 3))
  const luminance = color => {
    const linear = value => {
      const v = value / 255
      return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4
    }
    return 0.2126 * linear(color[0]) + 0.7152 * linear(color[1]) + 0.0722 * linear(color[2])
  }
  const contrast = (a, b) => {
    const [high, low] = [luminance(a), luminance(b)].sort((x, y) => y - x)
    return (high + 0.05) / (low + 0.05)
  }
  const under = node => {
    const chain = []
    for (let up = node; up; up = up.parentElement) chain.unshift(up)
    return chain.reduce((color, each) => {
      const fill = parsed(getComputedStyle(each).backgroundColor)
      return fill && fill[3] > 0 ? over(fill, color) : color
    }, [255, 255, 255, 1])
  }
  const anchor = node => {
    for (let up = node; up; up = up.parentElement) if (up.id) return up.id
    return ''
  }
  const classes = node => (node.getAttribute('class') || node.localName).trim().split(/\s+/).slice(0, 2).join('.')
  const found = []
  const mark = (node, kind, color, lies, label) => {
    if (!color || color[3] === 0) return
    const shown = over(color, lies)
    if (chroma(shown) < 40) return
    found.push([anchor(node), kind, label, Math.floor(contrast(shown, lies) * 100) / 100])
  }
  for (const node of document.querySelectorAll('body *')) {
    if (node.ownerSVGElement || !node.getClientRects().length) continue
    const style = getComputedStyle(node)
    if (style.visibility === 'hidden') continue
    const own = under(node)
    const outside = node.parentElement ? under(node.parentElement) : own
    if (node.localName === 'svg') {
      if (node.classList.contains('ic')) mark(node, 'icon', parsed(style.color), outside, classes(node))
      continue
    }
    const text = [...node.childNodes].filter(child => child.nodeType === 3).map(child => child.textContent).join('').trim()
    if (text) mark(node, 'text', parsed(style.color), own, text.slice(0, 32))
    mark(node, 'fill', parsed(style.backgroundColor), outside, classes(node))
    for (const side of ['Top', 'Right', 'Bottom', 'Left']) {
      if (parseFloat(style[`border${side}Width`]) > 0 && style[`border${side}Style`] !== 'none') {
        mark(node, 'border', parsed(style[`border${side}Color`]), outside, classes(node))
      }
    }
    if (style.boxShadow !== 'none') {
      for (const shadow of style.boxShadow.split(/,(?![^(]*\))/)) {
        const inset = shadow.includes('inset')
        mark(node, inset ? 'bar' : 'ring', parsed(shadow), inset ? own : outside, classes(node))
      }
    }
  }
  return found
}"""
# The views and the task's panel whose marks are measured, at the computer's width.
VIEWS = (
    ("tasks", "/", "#kanban"),
    ("waits", "/waits", "#waits-list"),
    ("backlog", "/backlog", "#backlog"),
    ("activity", "/activity", "#stage"),
    ("panel", f"/tasks/{RECEIPT}", "#panel"),
)


def marks_of(board: Board, window: OpenWindow) -> dict[str, float]:
    """The contrast of each mark of each view, by `THEME|VIEW|ANCHOR|KIND|LABEL`: the lowest,
    where one place has several. Animations stand still, so that a ring of a pulse is no mark."""
    found: dict[str, float] = {}
    for theme in THEMES:
        page = window(dark=theme == "dark").pages[0]
        page.set_default_timeout(WAIT)
        page.emulate_media(reduced_motion="reduce")
        page.clock.set_fixed_time(NOW)
        for view, tail, ready in VIEWS:
            visit(page, f"{board.url}{tail}", ready)
            page.wait_for_function(SETTLED)
            for anchor, kind, label, value in page.evaluate(MARKS):
                key = f"{theme}|{view}|{anchor}|{kind}|{label}"
                found[key] = min(value, found.get(key, value))
        page.context.close()
    return found


def test_each_mark_in_a_hue_keeps_its_contrast_of_today_in_light_and_dark(
    board: Board, window: OpenWindow
) -> None:
    today: dict[str, float] = json.loads((TODAY / "marks.json").read_text("utf-8"))
    found = marks_of(board, window)
    gone = sorted(today.keys() - found.keys())
    assert not gone, (
        "These marks of 2026-11-27 are not on the page. When the change removed one on "
        "purpose, remove its line from tests/browser/today/marks.json and say why in the "
        f"commit: {gone}"
    )
    lower = {
        key: (today[key], found[key])
        for key in sorted(today)
        if found[key] < today[key]
    }
    assert not lower, f"These marks lost contrast (today, now): {lower}"
