"""Hold the backlog view of task board-quirks-copy-mark-and-spacing (criteria 9 to 12): the
filter pills keep room across and between their lines; Read again turns its icon from its click
or the key R until the read page arrives, also through a push and a task frame's failed request,
and says "Reading…" where the owner asked for less motion; each item shows its file's path on one
line that scrolls sideways and buttons that only copy its start and drop commands; and the
groups fold, as the owner left them on his device, else the reviewer's items and Worth doing
open and the others folded, with a search, a pill, a link and the keys J and K opening the
group of what they reach and storing nothing.

The owner found the pills touching at 375 px, Read again with no sign, the command lines
wrapping and 170 items in five open groups, on 0.4.25 (2026-12-06)."""

import json
import re
from itertools import pairwise
from typing import TYPE_CHECKING
from urllib.parse import unquote

import pytest
from playwright.sync_api import expect

from browser.board_ui import STREAM_WAIT, WAIT, posts, visit
from fixtures.board import beside

if TYPE_CHECKING:
    from playwright.sync_api import Locator, Page, Route

    from browser.conftest import OpenWindow
    from browser.server import Board

RECEIPT = "#item--read-the-receipt-s-total-by-its-label"
RECEIPT_PATH = ".lem/state/backlog/read-the-receipt-s-total-by-its-label.md"
QUERY_ITEM = "export-in-one-query"
READ = "#backlog a[data-hotkey='KeyR']"
# The room the pills keep between them across and between their lines, less half a pixel of
# the layout's rounding.
ROOM = 8 - 0.5
PILLS = """() => [...document.querySelectorAll('.bl-filters .fchip')].map(pill => {
  const box = pill.getBoundingClientRect()
  return [box.left, box.top, box.right, box.bottom]
})"""
TURNS = "link => getComputedStyle(link.querySelector('svg.ic')).animationName"
SAYS = "link => getComputedStyle(link, '::after').content"
# How often a case looks again for the request it holds back, in milliseconds.
POLL = 100


def group(page: Page, key: str) -> Locator:
    return page.locator(f"#group-{key}")


def is_open(page: Page, key: str) -> bool:
    return group(page, key).evaluate("node => node.open")


def folds(page: Page) -> dict[str, bool]:
    """Each group of the page, open or folded."""
    return page.evaluate(
        """() => Object.fromEntries([...document.querySelectorAll('#bl-groups details.bl-group')]
          .map(group => [group.dataset.key, group.open]))"""
    )


def kept(page: Page) -> dict[str, bool]:
    """The groups the cookie of the device keeps, by their keys."""
    found = next(
        (one for one in page.context.cookies() if one["name"] == "lem_board"), None
    )
    if found is None:
        return {}
    return json.loads(unquote(found["value"])).get("bl", {})


def an_item(board: Board, slug: str, title: str, worth: str = "yes") -> None:
    """An item written into the backlog folder, which the board's next update shows."""
    beside.write(
        board.checkout / f"docs/backlog/{slug}.md",
        f"---\nworth: {worth}\n---\n\n# {title}\n\nA case in the browser suite.\n",
    )


def holding(page: Page) -> list[Route]:
    """The requests of Read again's read that the page sends, each held back until the case
    lets it go."""
    held: list[Route] = []

    def hold(route: Route) -> None:
        held.append(route)

    page.route(re.compile(r"/backlog\?read=1$"), hold)
    return held


def caught(page: Page, held: list[Route]) -> Route:
    """The one request of the read that the case holds back, once the page has sent it."""
    for _ in range(WAIT // POLL):
        if held:
            break
        page.wait_for_timeout(POLL)
    assert len(held) == 1, held
    return held[0]


def live(page: Page) -> None:
    expect(page.locator("#status .st-live")).to_contain_text(
        "live", timeout=STREAM_WAIT
    )


@pytest.mark.parametrize(
    "screen", [(375, 812), (430, 932), (820, 1180), (1440, 900)], ids=str
)
def test_the_filter_pills_keep_room_across_and_between_their_lines(
    board: Board, window: OpenWindow, screen: tuple[int, int]
) -> None:
    """Criterion 9: at every width the pills of a line stand apart, and a second line does
    not touch the first; at 375 px they take two lines."""
    page = window(screen, phone=screen[0] < 700).pages[0]
    page.set_default_timeout(WAIT)
    visit(page, f"{board.url}/backlog", "#backlog")
    boxes = page.evaluate(PILLS)
    lines: dict[int, list[list[float]]] = {}
    for one in boxes:
        lines.setdefault(round(one[1]), []).append(one)
    rows = [sorted(lines[top]) for top in sorted(lines)]
    if screen[0] == 375:
        assert len(rows) >= 2, rows
    for row in rows:
        for left, right in pairwise(row):
            assert right[0] - left[2] >= ROOM, (screen, left, right)
    for upper, lower in pairwise(rows):
        assert min(one[1] for one in lower) - max(one[3] for one in upper) >= ROOM, (
            screen,
            upper,
            lower,
        )


def test_read_again_turns_until_the_read_page_arrives_through_a_push_and_a_failed_frame(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 10: the icon turns from the click until the read page arrives. A push of the
    stream that morphs the backlog while the read waits, and a task frame whose request fails,
    leave it turning; the read page's arrival stops it."""
    page = window().pages[0]
    page.set_default_timeout(WAIT)
    visit(page, f"{board.url}/backlog", "#backlog")
    live(page)
    held = holding(page)
    page.route(re.compile(r"/tasks/a-task-that-fails"), lambda route: route.abort())
    link = page.locator(READ)
    expect(link).not_to_have_attribute("data-js-busy", "")
    assert link.evaluate(TURNS) == "none"
    link.click()
    expect(link).to_have_attribute("data-js-busy", "")
    assert link.evaluate(TURNS) == "turn"
    an_item(board, "a-push-while-it-reads", "A push while it reads")
    expect(page.locator("#item-a-push-while-it-reads")).to_be_visible(
        timeout=STREAM_WAIT
    )
    with page.expect_event("requestfailed"):
        page.evaluate(
            "url => { document.querySelector('turbo-frame#task').src = url }",
            board.task("a-task-that-fails"),
        )
    expect(link).to_have_attribute("data-js-busy", "")
    assert link.evaluate(TURNS) == "turn"
    caught(page, held).continue_()
    expect(page).to_have_url(re.compile(r"/backlog\?read=1$"))
    arrived = page.locator(READ)
    expect(arrived).not_to_have_attribute("data-js-busy", "")
    assert arrived.evaluate(TURNS) == "none"


def test_the_key_r_reads_again_and_with_less_motion_it_says_reading(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 10 and decision 4: the key R marks Read again as a click does; where the
    owner asked for less motion the icon does not turn and the button says "Reading…"."""
    page = window().pages[0]
    page.set_default_timeout(WAIT)
    page.emulate_media(reduced_motion="reduce")
    visit(page, f"{board.url}/backlog", "#backlog")
    held = holding(page)
    link = page.locator(READ)
    assert link.evaluate(SAYS) == "none"
    page.keyboard.press("r")
    expect(link).to_have_attribute("data-js-busy", "")
    assert link.evaluate(TURNS) == "none"
    assert link.evaluate(SAYS) == '"Reading…"'
    expect(link.locator(".bl-read-word")).to_be_hidden()
    caught(page, held).continue_()
    arrived = page.locator(READ)
    expect(arrived).not_to_have_attribute("data-js-busy", "")
    expect(arrived.locator(".bl-read-word")).to_be_visible()


def test_an_item_shows_its_path_on_one_line_and_buttons_that_only_copy(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 11: the reviewer's item shows its path on one line that scrolls sideways;
    "Copy drop command" puts its drop command on the clipboard, "Copy start command" and the
    key S its start command; nothing is sent to the server."""
    context = window((375, 812), phone=True)
    context.grant_permissions(["clipboard-read", "clipboard-write"])
    page = context.pages[0]
    page.set_default_timeout(WAIT)
    sent = posts(page)
    visit(page, f"{board.url}/backlog", "#backlog")
    item = page.locator(RECEIPT)
    item.locator("summary").click()
    path = item.locator(".bl-path")
    expect(path).to_have_text(RECEIPT_PATH)
    line = path.evaluate(
        """node => ({ height: node.clientHeight, lines: node.querySelector('code').getClientRects().length,
          wide: node.scrollWidth > node.clientWidth, overflow: getComputedStyle(node).overflowX })"""
    )
    assert line["lines"] == 1, line
    assert line["wide"] and line["overflow"] == "auto", line
    end = path.evaluate(
        "node => { node.scrollLeft = node.scrollWidth; return node.scrollLeft }"
    )
    assert end > 0
    drop = item.get_by_role("button", name="Copy drop command")
    expect(drop).to_have_text(re.compile(r"Copy drop command"))
    drop.click()
    assert page.evaluate("navigator.clipboard.readText()") == (
        f"lem proposals drop {RECEIPT_PATH}"
    )
    start = item.get_by_role("button", name="Copy start command")
    expect(start).to_be_visible()
    start.click()
    assert page.evaluate("navigator.clipboard.readText()") == f"/lem new {RECEIPT_PATH}"
    page.evaluate("navigator.clipboard.writeText('')")
    page.keyboard.press("j")
    expect(item).to_have_attribute("data-js-cur", "")
    page.keyboard.press("s")
    page.wait_for_function(
        "want => navigator.clipboard.readText().then(text => text === want)",
        arg=f"/lem new {RECEIPT_PATH}",
    )
    assert sent == []


def test_the_groups_open_first_as_the_owner_asked_and_keep_his_folds_on_the_device(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 12: on a device where he never opened or folded one, the reviewer's items and
    Worth doing are open, Later and Decided against folded. A group he opens or folds stays so
    after a reload and after the server's next update of the page."""
    page = window().pages[0]
    page.set_default_timeout(WAIT)
    visit(page, f"{board.url}/backlog", "#backlog")
    live(page)
    assert folds(page) == {"reviewer": True, "yes": True, "later": False, "no": False}
    expect(page.locator(f"#item-{QUERY_ITEM}")).to_be_hidden()
    group(page, "no").locator(":scope > summary").click()
    group(page, "yes").locator(":scope > summary").click()
    assert kept(page) == {"no": True, "yes": False}
    page.reload()
    expect(page.locator("#backlog")).to_be_visible()
    shown = {"reviewer": True, "yes": False, "later": False, "no": True}
    assert folds(page) == shown
    live(page)
    an_item(board, "an-update-of-the-page", "An update of the page")
    expect(page.locator("#item-an-update-of-the-page")).to_be_attached(
        timeout=STREAM_WAIT
    )
    assert folds(page) == shown


def test_a_link_the_keys_a_search_and_a_pill_open_what_they_reach_and_store_nothing(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 12 and decisions 5 and 8: a link to an item of Later opens Later and shows
    the item; a fold of it by hand stays through an update of the page. J opens the group of
    the item it reaches. A search opens the group of a hit and folds it again when it goes, and
    a pill opens its group. None of them is kept on the device."""
    page = window().pages[0]
    page.set_default_timeout(WAIT)
    visit(page, f"{board.url}/backlog#item-{QUERY_ITEM}", "#backlog")
    live(page)
    item = page.locator(f"#item-{QUERY_ITEM}")
    expect(item).to_be_visible()
    assert is_open(page, "later")
    assert kept(page) == {}
    group(page, "later").locator(":scope > summary").click()
    expect(item).to_be_hidden()
    an_item(board, "an-update-after-a-fold", "An update after a fold")
    expect(page.locator("#item-an-update-after-a-fold")).to_be_visible(
        timeout=STREAM_WAIT
    )
    assert not is_open(page, "later")
    expect(item).to_be_hidden()

    visit(page, f"{board.url}/backlog", "#backlog")
    page.context.clear_cookies()
    visit(page, f"{board.url}/backlog", "#backlog")
    assert not is_open(page, "later")
    for _ in range(len(folds(page)) + 4):
        if item.evaluate("node => node.hasAttribute('data-js-cur')"):
            break
        page.keyboard.press("j")
    expect(item).to_have_attribute("data-js-cur", "")
    expect(item).to_be_visible()
    assert is_open(page, "later")

    visit(page, f"{board.url}/backlog", "#backlog")
    assert not is_open(page, "later")
    page.locator("#bl-query").fill("monthly")
    expect(item).to_be_visible()
    assert is_open(page, "later")
    page.locator("#bl-query").fill("")
    expect(item).to_be_hidden()
    assert not is_open(page, "later")

    page.locator("#backlog .fchip[data-value='later']").click()
    expect(page).to_have_url(re.compile(r"worth=later"))
    expect(item).to_be_visible()
    assert kept(page) == {}
