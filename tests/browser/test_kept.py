"""Hold what a restyle of the board must keep, measured on its look of 2026-11-27 (commit
3aabb543): every act and way in of the owner's, at three phone widths, a tablet and a computer, in
light and dark; and the contrast of each mark in one of the six hues against what lies under it.

Both pass on that commit by design: they guard what must not get worse (criteria 6 and 8 of the
board's views, tight like Linear), and are no criterion's test line.
"""

import json
import re
from itertools import product
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from playwright.sync_api import expect

from browser.board_ui import GIFT, RECEIPT, STREAM_WAIT, WAIT, visit
from browser.chromium import DESKTOP, PHONE
from browser.test_sheets import CONFIRM, GATE, button, scroll_end, sheet
from fixtures.board import make
from fixtures.board.moments import NOW
from lem.records.holds import OwnerHold
from lem.records.task import Task
from lem.store import tasks

if TYPE_CHECKING:
    from playwright.sync_api import Locator, Page

    from browser.conftest import OpenWindow
    from browser.server import Board
    from lem.records.holds import OwnerWait
    from lem.records.task import Status

TODAY = Path(__file__).parent / "today"
# The widths of criterion 6: three phones, a tablet and the computer.
SCREENS = ((375, 812), PHONE, (430, 932), (820, 1180), DESKTOP)
THEMES = ("light", "dark")
# A task whose plan waits for the owner's Build, and one whose persona read he may skip.
PLANNED = "invoice-in-the-customer-s-language"
SKIPPED = "parcel-weight-on-the-label"
# The view each key opens, by the id of its link in the sidebar.
KEYS = (("w", "waits"), ("b", "backlog"), ("a", "activity"), ("t", "tasks"))
NOTE = "Wait for the export of the next month"
# A page is settled when each text the board draws in the browser is drawn: every markdown block,
# every chart.
SETTLED = """() => document.fonts.status === 'loaded' &&
  [...document.querySelectorAll('[data-controller~=markdown]')]
    .every(block => block.querySelector(':scope > .md-out')) &&
  [...document.querySelectorAll('.chart[data-src]')]
    .every(chart => chart.dataset.drawn && chart.dataset.drawn !== 'loading')"""


def held(board: Board, slug: str, ask: str, status: Status, on: OwnerWait) -> None:
    """A task that waits for the owner's answer on `on`, which the board asks with its own
    buttons."""
    hold = OwnerHold(on=on, since=NOW, line=f"The {on} waits for the owner")
    task = Task(slug=slug, ask=ask, opened=NOW, since=NOW, status=status, hold=hold)
    tasks.create(board.state, make.record(task, None, ()))


def press(control: Locator, *, touch: bool) -> None:
    """Tap on a touch screen, click elsewhere."""
    if touch:
        control.tap()
    else:
        control.click()


def answered(board: Board, slug: str, option: str) -> bool:
    return any(
        asked.answer is not None and asked.answer.option == option
        for asked in board.record(slug).task.questions
    )


def live(page: Page) -> None:
    """Wait until the page's stream is live, so that its first refresh does not cancel a press
    that loads a part of the page."""
    expect(page.locator("#status .st-live")).to_contain_text(
        "live", timeout=STREAM_WAIT
    )


def row_of(page: Page, slug: str) -> Locator:
    return page.locator(f"#waits-list article.wrow[data-task='{slug}']")


# The address a press of `submitter` loads: its form's fields, the note among them, sent by GET to
# the button's `formaction`, as the browser builds it.
CONFIRM_STEP = """submitter => {
  const query = new URLSearchParams(new FormData(submitter.form, submitter))
  return `${submitter.formAction}?${query}`
}"""


def breaker_acts(board: Board, page: Page, *, touch: bool) -> None:
    """Help, Park and Drop of the breaker, and the note field they carry. Park and Drop are
    each a submit button whose `formaction` is its confirm step: the case opens the address
    the press loads, since the press's own load of a part of the page is
    `test_sheets.test_breaker_drop_opens_a_confirm_sheet_and_carries_the_note`'s."""
    waits = f"{board.url}/waits"
    visit(page, waits, "#waits-list")
    form = row_of(page, GIFT).locator(".answer-form")
    note = form.locator('[name="words"]')
    expect(note).to_be_visible()
    note.fill(NOTE)
    expect(note).to_have_value(NOTE)
    steps: list[tuple[str, str]] = []
    for label, tail in (("Park…", "park"), ("Drop…", "drop")):
        control = form.get_by_role("button", name=label, exact=True)
        expect(control).to_be_visible()
        expect(control).to_be_enabled()
        expect(control).to_have_attribute("formaction", re.compile(rf"/{tail}$"))
        steps.append((control.evaluate(CONFIRM_STEP), label))
    for address, label in steps:
        visit(page, address, CONFIRM)
        found = sheet(page)
        expect(found.locator(".cf-head")).to_contain_text(label.removesuffix("…"))
        expect(found.locator('[name="words"]')).to_have_value(NOTE)
        expect(button(found)).to_be_visible()
    visit(page, waits, "#waits-list")
    live(page)
    form = row_of(page, GIFT).locator(".answer-form")
    form.locator('[name="words"]').fill(NOTE)
    help_ = form.get_by_role("button", name="Help", exact=True)
    expect(help_).to_be_enabled()
    with page.expect_response(lambda reply: reply.request.method == "POST") as sent:
        press(help_, touch=touch)
    assert sent.value.status < 400
    assert answered(board, GIFT, "help")


def board_answers(board: Board, page: Page, *, touch: bool) -> None:
    """Build on a plan that waits, and Yes on the skip of a persona read."""
    for slug, label, option in ((PLANNED, "Build", "build"), (SKIPPED, "Yes", "yes")):
        visit(page, f"{board.url}/waits", "#waits-list")
        live(page)
        control = row_of(page, slug).get_by_role("button", name=label, exact=True)
        expect(control).to_be_visible()
        expect(control).to_be_enabled()
        with page.expect_response(lambda reply: reply.request.method == "POST") as sent:
            press(control, touch=touch)
        assert sent.value.status < 400
        assert answered(board, slug, option)


def merge_approves_after_the_read(board: Board, page: Page) -> None:
    visit(page, board.task(RECEIPT, "/merge?in=waits"), CONFIRM)
    found = sheet(page)
    control = button(found)
    expect(control).to_be_visible()
    if found.locator(".cf-body").evaluate(
        "body => body.scrollHeight > body.clientHeight"
    ):
        expect(control).to_have_text(GATE)
        scroll_end(found)
    expect(control).to_have_text("Approve")
    expect(control).to_be_enabled()


def start_a_task(board: Board, page: Page, *, touch: bool) -> None:
    """The way to a new task, the "+" that opens the New task overlay and its Cancel, and Start
    a task on an item of the backlog."""
    visit(page, f"{board.url}/")
    new = page.locator("a.new-task:visible")
    expect(new).to_have_count(1)
    expect(new).to_have_attribute("href", re.compile(r"/new$"))
    press(new, touch=touch)
    expect(page.get_by_role("button", name="Start the task")).to_be_visible()
    press(page.get_by_role("button", name="Cancel"), touch=touch)
    expect(page.locator("#new-task")).to_be_hidden()
    visit(page, f"{board.url}/backlog", "#backlog")
    item = page.locator("#item-invoice-footer-wraps")
    press(item.locator("summary"), touch=touch)
    start = item.get_by_role("button", name="Start a task")
    expect(start).to_be_visible()
    live(page)
    opened = len(board.terminal.openings)
    press(start, touch=touch)
    expect(page.locator("#panel")).to_be_visible(timeout=WAIT)
    assert len(board.terminal.openings) == opened + 1


@pytest.mark.parametrize(
    ("screen", "theme"),
    list(product(SCREENS, THEMES)),
    ids=lambda value: value if isinstance(value, str) else "x".join(map(str, value)),
)
def test_every_act_and_way_in_works_at_each_width_in_light_and_dark(
    board: Board, window: OpenWindow, screen: tuple[int, int], theme: str
) -> None:
    held(
        board,
        PLANNED,
        "Print each invoice in the language of the customer",
        "planned",
        "plan",
    )
    held(
        board,
        SKIPPED,
        "Show the weight of the parcel on its label",
        "shaping",
        "skip-read",
    )
    touch = screen != DESKTOP
    page = window(screen, phone=touch, dark=theme == "dark").pages[0]
    page.set_default_timeout(WAIT)
    visit(page, f"{board.url}/")
    for key, view in KEYS:
        page.keyboard.press(key)
        expect(page.locator(f"#view-{view}")).to_have_attribute(
            "aria-current", "true", timeout=WAIT
        )
    breaker_acts(board, page, touch=touch)
    board_answers(board, page, touch=touch)
    merge_approves_after_the_read(board, page)
    start_a_task(board, page, touch=touch)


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
