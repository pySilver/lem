"""A picture of a task opens large in PhotoSwipe over the board (criteria 1 to 5 of
`docs/plans/2026-12-05-images-open-in-an-overlay.md`): in the four places that show one, with the
other pictures of its card or document a swipe or an arrow away, closed by Escape, a swipe down or
its close control with the board where it was, open through the board's redraw, and zoomed on a
phone by a double tap. A picture that has not opened yet gives the board its keys back at Escape,
at a move to another tab and at Back, and Cmd-K pressed as soon as the other tab shows opens the
search, also on a busy computer."""

import re
import struct
import zlib
from typing import TYPE_CHECKING

from msgspec.structs import replace
from playwright.sync_api import expect

from browser.board_ui import RECEIPT, WAIT, visit
from browser.chromium import DESKTOP
from fixtures.board.moments import NOW
from lem.store import tasks

if TYPE_CHECKING:
    from playwright.sync_api import Locator, Page

    from browser.conftest import OpenWindow
    from browser.server import Board
    from lem.records.task import Status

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


def panel(page: Page, slug: str) -> None:
    """The side panel shows the task `slug`."""
    expect(page.locator("#panel")).to_have_attribute("data-task", slug)


def move(board: Board, slug: str, status: Status) -> None:
    """The task `slug` takes `status` in its record, as a step of Lem would write it."""
    before = board.record(slug)
    tasks.update(
        board.state,
        slug,
        lambda older: replace(
            older, task=replace(older.task, status=status, since=NOW, hold=None)
        ),
        before.revision,
    )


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
