"""A picture of a task opens large in PhotoSwipe over the board (criteria 1 to 5 of
`docs/plans/2026-12-05-images-open-in-an-overlay.md`): in the four places that show one, with the
other pictures of its card or document a swipe or an arrow away, closed by Escape, a swipe down or
its close control with the board where it was, open through the board's redraw, and zoomed on a
phone by a double tap."""

import re
import struct
import zlib
from typing import TYPE_CHECKING

from playwright.sync_api import expect

from browser.board_ui import RECEIPT, STREAM_WAIT, WAIT, visit
from browser.chromium import DESKTOP, PHONE
from browser.test_keys import move, panel

if TYPE_CHECKING:
    from playwright.sync_api import Locator, Page

    from browser.conftest import OpenWindow
    from browser.server import Board

# The before-and-after pair `media/form-before.png` and `media/form-after.png` in "What we are
# building", and the Images card of the pictures no pair holds.
PAIR = "#shots-form"
IMAGES = "#images"
VIEWER = "#pictures-large .pswp"
# The picture the open viewer shows now.
SHOWN = f'{VIEWER} .pswp__item[aria-hidden="false"] img.pswp__img:not(.pswp__img--placeholder)'
# Each picture this file lays into the task's media, with its size and its color.
PICTURES = {
    "form-before": (1440, 900, b"\xe8\xe8\xee"),
    "form-after": (1440, 900, b"\x2e\x90\xb4"),
    "screen-1": (800, 600, b"\x90\xb4\x2e"),
    "screen-2": (600, 800, b"\xb4\x2e\x90"),
    # in place of the demo's picture, which the task's report shows
    "receipt-after": (900, 1200, b"\x2e\xb4\x90"),
}


def png(width: int, height: int, color: bytes) -> bytes:
    """A PNG of one color, `width` by `height` pixels."""
    rows = (b"\x00" + color * width) * height
    head = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return b"".join(
        (
            b"\x89PNG\r\n\x1a\n",
            chunk(b"IHDR", head),
            chunk(b"IDAT", zlib.compress(rows)),
            chunk(b"IEND", b""),
        )
    )


def chunk(kind: bytes, data: bytes) -> bytes:
    """One chunk of a PNG: its length, its kind, its data and their checksum."""
    checksum = struct.pack(">I", zlib.crc32(kind + data))
    return struct.pack(">I", len(data)) + kind + data + checksum


def lay(board: Board) -> None:
    """The pictures of PICTURES in the receipt task's media: a pair, two of the Images card, and
    the one its report shows."""
    media = board.state / "tasks" / RECEIPT / "media"
    for name, (width, height, color) in PICTURES.items():
        (media / f"{name}.png").write_bytes(png(width, height, color))


def shows(page: Page, name: str) -> None:
    """The open viewer shows the picture `name` of the task's media, at its own size."""
    expect(page.locator(VIEWER)).to_be_visible()
    picture = page.locator(SHOWN)
    expect(picture).to_have_attribute(
        "src", re.compile(rf"/tasks/{RECEIPT}/media/{re.escape(name)}$"), timeout=WAIT
    )
    width, height = page.evaluate(
        "src => { const img = new Image(); img.src = src; return img.decode().then(() => [img.naturalWidth, img.naturalHeight]) }",
        picture.get_attribute("src"),
    )
    assert (width, height) == PICTURES[name.removesuffix(".png")][:2], name


def closed(page: Page) -> None:
    expect(page.locator(VIEWER)).to_have_count(0)


def scroller(part: Locator) -> Locator:
    """The nearest box around `part` that scrolls, marked so that a locator finds it."""
    part.evaluate(
        "node => { let box = node.parentElement; while (box && !(box.scrollHeight > box.clientHeight"
        " && /auto|scroll/.test(getComputedStyle(box).overflowY))) box = box.parentElement;"
        " box.dataset.testScroller = '' }"
    )
    return part.page.locator("[data-test-scroller]")


def test_a_picture_opens_over_the_board_in_each_of_the_four_places_and_no_tab_opens(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 1: the Images card, the Before and After pair, a picture of the Files tab and a
    picture of a document of the Files tab each open in PhotoSwipe on the same page."""
    lay(board)
    context = window(DESKTOP)
    page = context.pages[0]
    places = (
        ("", f"{IMAGES} a.pic", "screen-2.png"),
        ("", f"{PAIR} a.pic", "form-after.png"),
        ("/artifacts/media/screen-1.png/", "#av-body a.pic", "screen-1.png"),
        ("/artifacts/report.md/", "#av-body .md a.pic", "receipt-after.png"),
    )
    for tail, links, name in places:
        visit(page, board.task(RECEIPT, tail), "#panel")
        address = page.url
        link = page.locator(links).last
        expect(link).not_to_have_attribute("target", "_blank")
        assert link.evaluate("link => link.href").endswith(f"/media/{name}")
        link.scroll_into_view_if_needed()
        link.click()
        shows(page, name)
        assert len(context.pages) == 1
        assert page.url == address
        page.keyboard.press("Escape")
        closed(page)


def test_the_arrows_go_through_the_pictures_of_the_card_in_their_order_and_one_alone_has_none(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 2: from `media/form-after.png` the left arrow shows `media/form-before.png`, and
    a picture alone in the Files tab opens with no arrow controls."""
    lay(board)
    page = window(DESKTOP).pages[0]
    visit(page, board.task(RECEIPT), PAIR)
    pair = page.locator(f"{PAIR} a.pic")
    names = page.locator("#building a.pic").evaluate_all(
        "links => links.filter(link => !link.closest('.md')).map(link => link.href.split('/').pop())"
    )
    pair.last.scroll_into_view_if_needed()
    pair.last.click()
    shows(page, "form-after.png")
    expect(page.locator(f"{VIEWER} .pswp__counter")).to_have_text(
        f"{names.index('form-after.png') + 1} / {len(names)}"
    )
    page.keyboard.press("ArrowLeft")
    shows(page, "form-before.png")
    page.keyboard.press("ArrowRight")
    shows(page, "form-after.png")
    page.locator(f"{VIEWER} .pswp__button--arrow--prev").click()
    shows(page, "form-before.png")
    page.keyboard.press("Escape")
    closed(page)

    visit(page, board.task(RECEIPT, "/artifacts/media/screen-1.png/"), "#av-body")
    page.locator("#av-body a.pic").click()
    shows(page, "screen-1.png")
    expect(page.locator(VIEWER)).to_contain_class("pswp--one-slide")
    expect(page.locator(f"{VIEWER} .pswp__button--arrow")).to_have_count(2)
    for arrow in page.locator(f"{VIEWER} .pswp__button--arrow").all():
        expect(arrow).to_be_hidden()
    page.keyboard.press("ArrowLeft")
    shows(page, "screen-1.png")


def test_escape_and_the_close_control_close_the_picture_and_leave_the_board_where_it_was(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 3: the panel scrolled to the pair, a picture opened and closed by Escape, then by
    its close control, then by Escape pressed at once, while it opens: the same address, the same
    task, the pair where it was; and no key of the board acts while it is open (J, K, Cmd-K)."""
    lay(board)
    page = window(DESKTOP).pages[0]
    visit(page, board.task(RECEIPT), PAIR)
    address = page.url
    pair = page.locator(f"{PAIR} a.pic")
    pair.last.scroll_into_view_if_needed()
    box = scroller(page.locator(PAIR))
    top = box.evaluate("box => box.scrollTop")
    assert top > 0
    where = page.locator(PAIR).bounding_box()
    for close in ("Escape", "control"):
        pair.last.click()
        shows(page, "form-after.png")
        for key in ("j", "k", "Meta+k", "Control+k"):
            page.keyboard.press(key)
        expect(page.locator("#search")).not_to_have_attribute("data-js-open", "")
        shows(page, "form-after.png")
        if close == "Escape":
            page.keyboard.press("Escape")
        else:
            page.locator(f"{VIEWER} .pswp__button--close").click()
        closed(page)
        assert page.url == address
        panel(page, RECEIPT)
        expect(page.locator("#ptab-overview")).to_have_attribute("aria-current", "page")
        assert box.evaluate("box => box.scrollTop") == top
        assert page.locator(PAIR).bounding_box() == where
    # at once: Escape while the picture opens, before PhotoSwipe reads a key
    pair.last.click()
    page.keyboard.press("Escape")
    closed(page)
    panel(page, RECEIPT)
    assert page.url == address


def test_an_open_picture_stays_open_while_the_board_redraws_the_panel_and_refreshes(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 4: the task's state changes while a picture is open, and the stream redraws its
    panel; then the page refreshes by a morph. The picture is still open after each, and its arrow
    still goes to the other picture."""
    lay(board)
    page = window(DESKTOP).pages[0]
    visit(page, board.task(RECEIPT), PAIR)
    expect(page.locator("#status .st-live")).to_contain_text("live", timeout=WAIT)
    pill = page.locator("#p-head .pill")
    said = pill.inner_text()
    pair = page.locator(f"{PAIR} a.pic")
    pair.last.scroll_into_view_if_needed()
    pair.last.click()
    shows(page, "form-after.png")
    root = page.locator(VIEWER)
    root.evaluate("node => { node.lemMark = 'kept' }")
    move(board, RECEIPT, "landing")
    expect(pill).not_to_have_text(said, timeout=STREAM_WAIT)
    shows(page, "form-after.png")
    assert root.evaluate("node => node.lemMark === 'kept'")

    page.evaluate(
        "() => new Promise(done => { document.addEventListener('turbo:morph', done, { once: true });"
        " Turbo.session.refresh(location.href) })"
    )
    shows(page, "form-after.png")
    assert root.evaluate("node => node.lemMark === 'kept'")
    page.keyboard.press("ArrowLeft")
    shows(page, "form-before.png")


def test_on_a_phone_a_double_tap_zooms_the_picture_in_and_out_and_a_swipe_down_closes_it(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 5, and criterion 3's swipe down: at 390 px wide with touch, a double tap on
    `media/form-after.png` zooms it in, a second zooms it out, and a swipe down closes it."""
    lay(board)
    page = window(PHONE, phone=True).pages[0]
    visit(page, board.task(RECEIPT), PAIR)
    pair = page.locator(f"{PAIR} a.pic")
    pair.last.scroll_into_view_if_needed()
    pair.last.tap()
    shows(page, "form-after.png")
    root = page.locator(VIEWER)
    expect(root).to_contain_class("pswp--zoom-allowed")
    x, y = PHONE[0] / 2, PHONE[1] / 2
    for zoomed in (True, False):
        page.wait_for_timeout(400)
        page.touchscreen.tap(x, y)
        page.wait_for_timeout(80)
        page.touchscreen.tap(x, y)
        if zoomed:
            expect(root).to_contain_class("pswp--zoomed-in")
        else:
            expect(root).not_to_contain_class("pswp--zoomed-in")
    page.wait_for_timeout(400)
    swipe(page, x, y, y + 300)
    closed(page)
    panel(page, RECEIPT)


def swipe(page: Page, x: float, start: float, end: float) -> None:
    """One finger from (x, start) down to (x, end) and off the glass."""
    touch = page.context.new_cdp_session(page)
    steps = 10
    touch.send(
        "Input.dispatchTouchEvent",
        {"type": "touchStart", "touchPoints": [{"x": x, "y": start}]},
    )
    for step in range(1, steps + 1):
        touch.send(
            "Input.dispatchTouchEvent",
            {
                "type": "touchMove",
                "touchPoints": [{"x": x, "y": start + (end - start) * step / steps}],
            },
        )
    touch.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    touch.detach()
