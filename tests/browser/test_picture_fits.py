"""A picture of a task fits its place before a click (criterion 6 of
`docs/plans/2026-12-05-images-open-in-an-overlay.md`): at most as wide as its column and no taller
than the window, with its proportions kept, whole, with no scroll inside it; a picture smaller than
its column keeps its own size. Each holds in the four places that show a picture, on a computer and
at a phone's width. The criterion's example: a screenshot of 1170 by 2532 in a column 600 px wide,
in a window 900 px high, shows 900 px tall and about 416 px wide."""

from typing import TYPE_CHECKING, TypedDict

from playwright.sync_api import expect

from browser.board_ui import RECEIPT, visit
from browser.chromium import DESKTOP, PHONE
from browser.test_pictures import png

if TYPE_CHECKING:
    from collections.abc import Iterator

    from playwright.sync_api import Locator, Page

    from browser.conftest import OpenWindow
    from browser.server import Board


class Measure(TypedDict):
    """What MEASURE reads of a picture in its place, in CSS pixels."""

    width: float
    height: float
    link_width: float
    link_height: float
    column: float
    window: float
    natural: list[int]
    cropped: bool
    seen: bool


# A phone's screenshot, the size of the criterion's example.
TALL = (1170, 2532)
# A picture narrower than every column, at a phone's width too.
SMALL = (160, 120)
# The width the panel takes when the owner drags its grip far to the left (the splitter
# controller sets `--pw` on the stage); the stage holds it to 960 px of a window 1440 px wide, so
# each column is wider than the example's 416 px.
WIDE = "1200px"
# Each place that shows a picture: the page under the task, the picture's link, and its file in
# the task's media. The Images card, the Before and After pair of "What we are building", the Files
# tab's picture, and the figure of a markdown document of the Files tab.
PLACES = (
    ("", "#images a.pic", "screen-2"),
    ("", "#shots-form a.pic", "form-after"),
    ("/artifacts/media/screen-1.png/", "#av-body > a.pic", "screen-1"),
    ("/artifacts/report.md/", "#av-body .md .figure > a.pic", "receipt-after"),
)
NAMES = ("form-before", "form-after", "screen-1", "screen-2", "receipt-after")
# What the page reads of a picture once its bottom is at the bottom of the box that scrolls it: the
# picture's and its link's boxes, its column's width (the content box of the link's parent, or the
# link's track when that parent is a grid), the window's height, the picture's own size, whether
# its link hides a part of it or scrolls it, and whether the page shows the picture at the middle
# of each of its four edges, under no other part and inside the box that scrolls it (not at a
# corner, which its link's round corner hides).
MEASURE = """img => {
  img.scrollIntoView({ block: 'end' })
  const pic = img.getBoundingClientRect()
  const holder = img.parentElement
  const link = holder.getBoundingClientRect()
  const column = holder.parentElement
  const style = getComputedStyle(column)
  const tracks = style.display === 'grid' ? style.gridTemplateColumns.split(' ').map(parseFloat) : []
  const inner = tracks.length
    ? tracks[[...column.children].indexOf(holder) % tracks.length]
    : column.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight)
  const x = (pic.left + pic.right) / 2
  const y = (pic.top + pic.bottom) / 2
  const edges = [[x, pic.top + 1], [x, pic.bottom - 1], [pic.left + 1, y], [pic.right - 1, y]]
  return {
    width: pic.width, height: pic.height, link_width: link.width, link_height: link.height,
    column: inner, window: innerHeight, natural: [img.naturalWidth, img.naturalHeight],
    cropped: holder.scrollWidth > holder.clientWidth || holder.scrollHeight > holder.clientHeight,
    seen: edges.every(([left, top]) => document.elementFromPoint(left, top) === img),
  }
}"""


def lay(board: Board, size: tuple[int, int]) -> None:
    """Each picture of the receipt task's media at `size`."""
    media = board.state / "tasks" / RECEIPT / "media"
    for name in NAMES:
        (media / f"{name}.png").write_bytes(png(*size, b"\x2e\x90\xb4"))


def measured(picture: Locator) -> Measure:
    """The measures of MEASURE, once the picture has loaded."""
    picture.scroll_into_view_if_needed()
    picture.page.wait_for_function(
        "img => img.complete && img.naturalWidth > 0", arg=picture.element_handle()
    )
    return picture.evaluate(MEASURE)


def places(page: Page, board: Board, width: str = "") -> Iterator[tuple[str, Measure]]:
    """The measures of the picture in each place, the panel at `width` when one is given, each as
    it is read, so that a case fails at the first place where the picture does not fit."""
    for tail, links, name in PLACES:
        visit(page, board.task(RECEIPT, tail), "#panel")
        if width:
            page.locator("#stage").evaluate(
                "(stage, width) => stage.style.setProperty('--pw', width)", width
            )
        link = page.locator(links).filter(has=page.locator(f'img[src$="/{name}.png"]'))
        expect(link).to_have_count(1)
        size = page.viewport_size or {"width": 0}
        where = f"{size['width']} px wide, panel {width or 'usual'}: {links}"
        yield where, measured(link.locator("img"))


def whole(where: str, found: Measure) -> None:
    """The tall picture is at its own proportions, no wider than its column and no taller than the
    window, and its link holds all of it, with no part hidden and no scroll of its own."""
    width, height = found["width"], found["height"]
    assert found["natural"] == list(TALL), where
    assert width <= found["column"] + 0.5, (where, found)
    assert height <= found["window"], (where, found)
    assert abs(width - height * TALL[0] / TALL[1]) <= 2, (where, found)
    assert found["link_width"] <= width + 2.5, (where, found)
    assert found["link_height"] <= height + 2.5, (where, found)
    assert not found["cropped"], (where, found)


def test_a_tall_picture_is_no_taller_than_the_window_and_no_wider_than_its_column(
    board: Board, window: OpenWindow
) -> None:
    """A screenshot of 1170 by 2532 in each place: in a window 900 px high and a column wider than
    416 px, it shows 900 px tall and about 416 px wide; in the panel's usual width, and at 390 px,
    its column's width holds it narrower, and so lower."""
    lay(board, TALL)
    page = window(DESKTOP).pages[0]
    for where, found in places(page, board, WIDE):
        whole(where, found)
        assert found["column"] >= 416, (where, found)
        assert abs(found["height"] - found["window"]) <= 1, (where, found)
        assert abs(found["width"] - 416) <= 2, (where, found)
    for where, found in places(page, board):
        whole(where, found)
    phone = window(PHONE, phone=True).pages[0]
    for where, found in places(phone, board):
        whole(where, found)
        assert abs(found["width"] - found["column"]) <= 2.5, (where, found)
        assert found["seen"], (where, found)


def test_a_small_picture_keeps_its_own_size_in_each_of_the_four_places(
    board: Board, window: OpenWindow
) -> None:
    """A picture of 160 by 120, narrower than each column, shows at 160 by 120 in each place,
    its link around it, whole, on a computer and at 390 px."""
    lay(board, SMALL)
    for screen in (DESKTOP, PHONE):
        page = window(screen, phone=screen == PHONE).pages[0]
        for where, found in places(page, board):
            assert (found["width"], found["height"]) == SMALL, (where, found)
            assert found["link_width"] <= SMALL[0] + 2.5, (where, found)
            assert found["seen"], (where, found)
