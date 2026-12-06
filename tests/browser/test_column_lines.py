"""The bar above the view names it and holds no status, and each column of Tasks says its own
under its name (criteria 1, 2, 3, 6 and 7 of the board's status said once): the afternoon with a
queued task and a pull request that is not green in Checks and review, at three phone widths, a
tablet and a computer, in light and dark. Each line shows under its column's name, the amber part
in amber, no text of the bar or of a column's head is cut or lies over another, and above a
phone's width the names of the open columns stand on one line."""

import json
import re
from itertools import product
from typing import TYPE_CHECKING
from urllib.parse import quote

import pytest
from playwright.sync_api import expect

from browser.board_ui import WAIT, box, in_screen, visit
from browser.chromium import DESKTOP, PHONE
from fixtures.board import make
from fixtures.board.moments import NOW
from lem.board.prefs import COOKIE
from lem.records.landing.propose import Proposed
from lem.records.landing.record import Landing, Pull
from lem.records.task import Task
from lem.store import tasks

if TYPE_CHECKING:
    from playwright.sync_api import Locator, Page

    from browser.conftest import OpenWindow
    from browser.server import Board

# The widths of criterion 7: three phones, a tablet and the computer.
SCREENS = ((375, 812), PHONE, (430, 932), (820, 1180), DESKTOP)
THEMES = ("light", "dark")
# The phone's rules apply up to this width (`board.css`).
PHONE_WIDTH = 700
LINES = (
    ("build", "2 at work · 1 queued"),
    ("checks", "1 pull request open, not green"),
    ("done", "2 landed today"),
)
TIP = "c" * 40
BASE = "d" * 40
# The owner's amber, `--you` of lem.css, the same in light and in dark.
AMBER = "rgb(180, 144, 46)"
# Whether the element's text is wider than the element shows, that is, cut.
CUT = "part => part.scrollWidth > part.clientWidth + 1"


def queued(board: Board) -> None:
    """A task in Building that waits for its turn."""
    task = Task(
        slug="tax-on-shipping",
        ask="Charge the tax on the shipping too",
        opened=NOW,
        since=NOW,
        status="queued",
    )
    tasks.create(board.state, make.record(task, None, ()))


def not_green(board: Board) -> None:
    """A task in Checks and review whose pull request 122 is open and not green, and whose
    merge the merge agent reads."""
    url = "https://github.com/acme/shop/pull/122"
    landing = Landing(
        phase="open",
        pull=Pull(number=122, url=url, title="Coupon codes ignore case"),
        proposed=Proposed(
            tip=TIP,
            base=BASE,
            green=False,
            reasons=("a decision was taken without the owner",),
            who_acts="merger",
            at=NOW,
        ),
    )
    task = Task(
        slug="coupon-codes-ignore-case",
        ask="Coupon codes ignore upper and lower case",
        opened=NOW,
        since=NOW,
        status="open",
    )
    tasks.create(board.state, make.record(task, landing, ()))


def apart(one: Locator, other: Locator) -> None:
    """The two parts do not lie over each other."""
    left, top, width, height = box(one)
    o_left, o_top, o_width, o_height = box(other)
    beside = left + width <= o_left + 1 or o_left + o_width <= left + 1
    above = top + height <= o_top + 1 or o_top + o_height <= top + 1
    assert beside or above, (one, other)


def whole(part: Locator) -> None:
    """The part's text is not cut."""
    assert not part.evaluate(CUT), part.inner_text()


def bar_names_the_view(page: Page, title: str, screen: tuple[int, int]) -> None:
    """Criteria 1 and 6: the bar holds the view's name, and no status; the base its tasks
    land on is the sidebar's repository hover only (task board-quirks-copy-mark-and-spacing,
    criterion 8)."""
    bar = page.locator("#bar")
    name = bar.locator("h1")
    expect(name).to_have_text(title)
    expect(bar.locator(".bar-base")).to_have_count(0)
    expect(bar.locator(".chip")).to_have_count(0)
    expect(bar.locator(".sum")).to_have_count(0)
    whole(name)
    in_screen(name, screen)
    if screen[0] > PHONE_WIDTH:
        search = bar.locator(".bar-search")
        expect(search).to_be_visible()
        apart(name, search)


def line_under_its_name(page: Page, key: str, said: str, *, phone: bool) -> None:
    """Criteria 2 and 7: the column's line shows under its name, whole, and over its cards."""
    column = page.locator(f"#col-{key}")
    line = column.locator(".col-line")
    if phone:
        page.locator(f"#ktab-{key}").click()
        expect(page.locator(f"#ktab-{key}")).to_have_attribute("data-js-on", "true")
        expect(column.locator(".col-name")).to_be_hidden()
    expect(line).to_be_visible()
    expect(line).to_have_text(said)
    whole(line)
    if not phone:
        name = column.locator(".col-name")
        assert box(line)[1] >= box(name)[1] + box(name)[3] - 1
        apart(line, column.locator(".col-head em"))
        apart(line, column.locator(".col-head .ibtn"))
    first = column.locator("article.tc").first
    assert box(line)[1] + box(line)[3] <= box(first)[1] + 1


def names_on_one_line(page: Page) -> None:
    """Criterion 7: above a phone's width, the name of every open column stands at the same top,
    whether its column has a line under the name or not, and their cards start level."""
    for part in (".col-name", ".col-body"):
        found = page.locator(f"#kanban .col:not(.folded) {part}").all()
        tops = [box(each)[1] for each in found]
        assert len(tops) > 1, part
        assert max(tops) - min(tops) <= 1, (part, tops)


@pytest.mark.parametrize(
    ("screen", "theme"),
    list(product(SCREENS, THEMES)),
    ids=lambda value: value if isinstance(value, str) else "x".join(map(str, value)),
)
def test_each_column_says_its_line_under_its_name_at_each_width_in_light_and_dark(
    board: Board, window: OpenWindow, screen: tuple[int, int], theme: str
) -> None:
    queued(board)
    not_green(board)
    phone = screen[0] <= PHONE_WIDTH
    page = window(screen, phone=screen != DESKTOP, dark=theme == "dark").pages[0]
    page.set_default_timeout(WAIT)
    visit(page, f"{board.url}/", "#kanban")
    bar_names_the_view(page, "Tasks", screen)
    expect(page.locator("#col-you .col-line")).to_have_count(0)
    for key, said in LINES:
        line_under_its_name(page, key, said, phone=phone)
    if not phone:
        names_on_one_line(page)
    amber = page.locator("#col-line-checks span.a-you")
    expect(amber).to_have_text("1 pull request open, not green")
    dim = page.locator("#col-line-build span").first
    color = "part => getComputedStyle(part).color"
    assert amber.evaluate(color) != dim.evaluate(color)
    visit(page, f"{board.url}/waits", "#waits-list")
    bar_names_the_view(page, "Waits for you", screen)
    now = page.locator("#waits-now")
    expect(now).to_have_text("Now 4")
    whole(now)
    in_screen(now, screen)
    apart(now, page.locator("#waits-list > *").first)


@pytest.mark.parametrize(
    "screen",
    [one for one in SCREENS if one[0] <= PHONE_WIDTH],
    ids=lambda value: "x".join(map(str, value)),
)
def test_a_column_folded_on_a_computer_shows_its_line_and_its_cards_whole_on_a_phone(
    board: Board, window: OpenWindow, screen: tuple[int, int]
) -> None:
    """Criterion 7: the fold is the cookie's, so a phone draws the columns the owner folded on a
    computer as folded too; there each one's line still stands over its cards, and its head
    leaves the cards their room."""
    queued(board)
    not_green(board)
    context = window(screen, phone=True)
    folded = json.dumps({"folded": [key for key, _said in LINES]})
    context.add_cookies([{"name": COOKIE, "value": quote(folded), "url": board.url}])
    page = context.pages[0]
    page.set_default_timeout(WAIT)
    visit(page, f"{board.url}/", "#kanban")
    for key, said in LINES:
        column = page.locator(f"#col-{key}")
        expect(column).to_have_class(re.compile(r"\bfolded\b"))
        line_under_its_name(page, key, said, phone=True)
        body = column.locator(".col-body")
        first = column.locator("article.tc").first
        assert box(first)[1] >= box(body)[1] - 1
        assert box(first)[1] + box(first)[3] <= box(body)[1] + box(body)[3] + 1


def test_a_folded_column_signs_its_amber_with_a_dot_on_its_head(
    board: Board, window: OpenWindow
) -> None:
    """The task folded-column-keeps-amber-sign: on a computer, a folded Checks and review whose
    line says its pull request is not green, and a folded Waits for you whose card carries the
    chip "not green", each show the amber dot on the head; a folded Building, with nothing in
    amber, shows none; and once unfolded, a column shows no dot, its amber in view again."""
    queued(board)
    not_green(board)
    context = window(DESKTOP)
    folded = json.dumps({"folded": ["you", "build", "checks"]})
    context.add_cookies([{"name": COOKIE, "value": quote(folded), "url": board.url}])
    page = context.pages[0]
    page.set_default_timeout(WAIT)
    visit(page, f"{board.url}/", "#kanban")
    for key in ("you", "checks"):
        dot = page.locator(f"#col-head-{key} .col-amber")
        expect(dot).to_be_visible()
        assert dot.evaluate("dot => getComputedStyle(dot).backgroundColor") == AMBER
        name = page.locator(f"#col-{key} .col-name")
        assert box(dot)[1] >= box(name)[1] + box(name)[3] - 1
    expect(page.locator("#col-head-build .col-amber")).to_have_count(0)
    page.locator("#col-checks button").click()
    expect(page.locator("#col-checks")).not_to_have_class(re.compile(r"\bfolded\b"))
    expect(page.locator("#col-head-checks .col-amber")).to_be_hidden()
    expect(page.locator("#col-line-checks span.a-you")).to_be_visible()
