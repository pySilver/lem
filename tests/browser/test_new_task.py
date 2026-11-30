"""The New task overlay in Chromium: "+" and N open it over the view on the screen, Esc, Cancel
and a click beside the box close it and keep the owner's words, an image pasted, dropped or
picked shows as a preview with an "×", and a start with images closes it with the new task on the
board, or comes back refused with the line and the draft kept.

What no case here reaches: the iPhone's own photo picker and what Safari sends for a pasted
screenshot (the cases make each file themselves and pick it through the file input), and a
phone's keyboard (the cases hold the layout that keeps "Start the task" above it: the overlay's
top bar).
"""

import base64
import struct
import zlib
from typing import TYPE_CHECKING
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import expect

from browser.board_ui import RECEIPT, WAIT, box, in_screen, visit
from browser.chromium import DESKTOP, PHONE
from browser.test_close_refresh import count_on, counts, live
from browser.test_keys import panel, seed
from lem.store import places, tasks

if TYPE_CHECKING:
    from playwright.sync_api import Locator, Page

    from browser.conftest import OpenWindow
    from browser.server import Board

OVERLAY = "#new-task"
OPEN = "#new-task[data-js-open]"
WORDS = "the card cuts its title"
TAKES = "PNG, JPEG, GIF or WebP"
# A file of the clipboard or of a drop, made in the page: `[name, type, base64]`.
MAKE = """([target, kind, files]) => {
  const data = new DataTransfer()
  for (const [name, type, body] of files) {
    data.items.add(new File([Uint8Array.from(atob(body), c => c.charCodeAt(0))], name, { type }))
  }
  const into = document.querySelector(target)
  const made = kind === 'paste'
    ? new ClipboardEvent('paste', { clipboardData: data, bubbles: true, cancelable: true })
    : new DragEvent('drop', { dataTransfer: data, bubbles: true, cancelable: true })
  into.dispatchEvent(made)
}"""


def png(red: int, green: int, blue: int, size: int = 8) -> bytes:
    """A PNG of one color, `size` pixels square."""

    def chunk(kind: bytes, body: bytes) -> bytes:
        crc = zlib.crc32(kind + body)
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", crc)

    row = b"\x00" + bytes((red, green, blue)) * size
    head = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    return b"".join(
        (
            b"\x89PNG\r\n\x1a\n",
            chunk(b"IHDR", head),
            chunk(b"IDAT", zlib.compress(row * size)),
            chunk(b"IEND", b""),
        )
    )


RED = png(200, 60, 40)
BLUE = png(40, 90, 200)


def given(name: str, kind: str, body: bytes) -> list[str]:
    return [name, kind, base64.b64encode(body).decode()]


def pasted(page: Page, *files: list[str]) -> None:
    page.evaluate(MAKE, [f"{OVERLAY} textarea", "paste", list(files)])


def dropped(page: Page, *files: list[str]) -> None:
    page.evaluate(MAKE, [f"{OVERLAY} .nt-box", "drop", list(files)])


def words(page: Page) -> Locator:
    return page.locator(f"{OVERLAY} textarea")


def shots(page: Page) -> Locator:
    return page.locator(f"{OVERLAY} .nt-shot")


def held(page: Page) -> int:
    """How many images the file input holds, which the form posts."""
    return page.locator(f"{OVERLAY} .nt-file").evaluate("input => input.files.length")


def query(page: Page) -> dict[str, list[str]]:
    return parse_qs(urlsplit(page.url).query)


def desktop(board: Board, window: OpenWindow, tail: str, ready: str) -> Page:
    page = window(DESKTOP).pages[0]
    page.set_default_timeout(WAIT)
    visit(page, f"{board.url}{tail}", ready)
    return page


def test_n_opens_the_overlay_over_the_backlog_and_each_way_out_keeps_the_view_and_words(
    board: Board, window: OpenWindow
) -> None:
    """Criteria 1 and 4: N and "+" open the overlay over the view on the screen, and Esc,
    Cancel and a click beside the box close it on the same view; the words stay."""
    page = desktop(board, window, "/backlog", "#backlog")
    address = page.url
    expect(page.locator(OVERLAY)).to_be_hidden()
    page.keyboard.press("n")
    expect(page.locator(OPEN)).to_be_visible()
    expect(page.locator("#backlog")).to_be_attached()
    expect(words(page)).to_be_focused()
    assert page.url == address
    words(page).fill(WORDS)
    page.mouse.click(24, 450)
    expect(page.locator(OVERLAY)).to_be_hidden()
    assert page.url == address
    page.keyboard.press("n")
    expect(words(page)).to_have_value(WORDS)
    page.locator(f"{OVERLAY} .nt-start").focus()
    page.keyboard.press("Escape")
    expect(page.locator(OVERLAY)).to_be_hidden()
    page.locator("a.new-task:visible").click()
    expect(page.locator(OPEN)).to_be_visible()
    expect(words(page)).to_have_value(WORDS)
    page.get_by_role("button", name="Cancel").click()
    expect(page.locator(OVERLAY)).to_be_hidden()
    expect(page.locator("#backlog")).to_be_visible()
    assert page.url == address


def test_escape_closes_the_overlay_and_leaves_the_task_panel_under_it(
    board: Board, window: OpenWindow
) -> None:
    """Plan talk, question 8: the overlay takes Escape before the panel's close key."""
    page = desktop(board, window, f"/tasks/{RECEIPT}", "#panel")
    page.keyboard.press("n")
    expect(page.locator(OPEN)).to_be_visible()
    page.get_by_role("button", name="Add image").focus()
    page.keyboard.press("Escape")
    expect(page.locator(OVERLAY)).to_be_hidden()
    panel(page, RECEIPT)
    expect(page.locator("#panel")).to_be_visible()


def test_a_selection_that_ends_on_the_dimmed_board_leaves_the_overlay_open(
    board: Board, window: OpenWindow
) -> None:
    """Review 1, finding 4: a press in the box released beside it (a drag that selects the
    words) is a click on the overlay itself, and keeps it open; a press beside the box closes
    it."""
    page = desktop(board, window, "/backlog", "#backlog")
    page.keyboard.press("n")
    words(page).fill(WORDS)
    left, top, width, height = box(words(page))
    page.mouse.move(left + width / 2, top + height / 2)
    page.mouse.down()
    page.mouse.move(24, 450, steps=5)
    page.mouse.up()
    expect(page.locator(OPEN)).to_be_visible()
    page.mouse.click(24, 450)
    expect(page.locator(OVERLAY)).to_be_hidden()
    expect(words(page)).to_have_value(WORDS)


def test_on_a_computer_the_overlay_is_one_column_in_a_box_over_the_dimmed_board(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 2: at 1440 pixels a centered box of 640 over a dimmed board, the label above
    a text box as wide as the box, the previews under it, "Add image" at the bottom left and
    "Cancel" and "Start the task" at the bottom right."""
    page = desktop(board, window, "/", "#kanban")
    page.keyboard.press("n")
    expect(page.locator(OPEN)).to_be_visible()
    pasted(page, given("image.png", "image/png", RED))
    expect(shots(page)).to_have_count(1)
    shade = page.locator(OVERLAY).evaluate(
        "node => getComputedStyle(node).backgroundColor"
    )
    assert shade not in {"rgba(0, 0, 0, 0)", "transparent"}, shade
    left, top, width, height = box(page.locator(f"{OVERLAY} .nt-box"))
    assert width == 640
    assert abs(left + width / 2 - DESKTOP[0] / 2) <= 1
    assert top < DESKTOP[1] / 3
    label = box(page.locator(f"{OVERLAY} label"))
    field = box(words(page))
    shot = box(shots(page).first)
    assert label[1] + label[3] <= field[1]
    assert label[0] == field[0] == shot[0]
    assert field[2] == width - 2 * (field[0] - left)
    assert field[1] + field[3] <= shot[1]
    add = box(page.get_by_role("button", name="Add image"))
    cancel = box(page.get_by_role("button", name="Cancel"))
    start = box(page.get_by_role("button", name="Start the task"))
    assert shot[1] + shot[3] <= min(add[1], cancel[1], start[1])
    assert add[0] == field[0]
    assert add[0] + add[2] < cancel[0] < cancel[0] + cancel[2] < start[0]
    assert abs(start[0] + start[2] - (field[0] + field[2])) <= 1
    assert top + height <= DESKTOP[1]


def test_on_a_phone_the_overlay_fills_the_screen_and_start_is_in_its_top_bar(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 3: at 390 pixels the overlay fills the screen, and "Start the task" stands
    in its top bar, above the box, where the keyboard cannot cover it."""
    page = window(PHONE, phone=True).pages[0]
    page.set_default_timeout(WAIT)
    visit(page, f"{board.url}/", "#kanban")
    page.locator("a.new-task:visible").tap()
    expect(page.locator(OPEN)).to_be_visible()
    assert box(page.locator(f"{OVERLAY} .nt-box")) == (0, 0, *PHONE)
    start = page.get_by_role("button", name="Start the task")
    cancel = page.get_by_role("button", name="Cancel")
    expect(start).to_be_in_viewport()
    in_screen(start, PHONE)
    in_screen(cancel, PHONE)
    field = box(words(page))
    for button in (start, cancel):
        _left, top, _width, height = box(button)
        assert top + height <= field[1]
        assert top < PHONE[1] / 10
        assert height >= 44
    assert field[2] == PHONE[0] - 2 * field[0]


def test_a_pasted_dropped_or_picked_image_shows_a_preview_and_its_x_removes_it(
    board: Board, window: OpenWindow
) -> None:
    """Criteria 5 and 6: two pasted screenshots show two previews, "×" on the first leaves
    one, and an image dropped on the overlay or picked with "Add image" shows as well; the
    file input holds each, so the form posts them."""
    page = desktop(board, window, "/", "#kanban")
    page.keyboard.press("n")
    pasted(
        page,
        given("image.png", "image/png", RED),
        given("image.png", "image/png", BLUE),
    )
    expect(shots(page)).to_have_count(2)
    assert held(page) == 2
    page.get_by_role("button", name="Remove image 1").click()
    expect(shots(page)).to_have_count(1)
    assert held(page) == 1
    dropped(page, given("photo.webp", "image/webp", b"RIFF\x00\x00\x00\x00WEBPVP8 "))
    expect(shots(page)).to_have_count(2)
    with page.expect_file_chooser() as chooser:
        page.get_by_role("button", name="Add image").click()
    chooser.value.set_files(
        files=[{"name": "IMG_0001.jpeg", "mimeType": "image/jpeg", "buffer": RED}]
    )
    expect(shots(page)).to_have_count(3)
    assert held(page) == 3
    names = page.locator(f"{OVERLAY} .nt-file").evaluate(
        "input => [...input.files].map(file => file.name)"
    )
    assert names == ["image.png", "photo.webp", "IMG_0001.jpeg"]


def test_another_format_is_refused_at_once_with_the_line_that_names_it(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 10, the page's half: a pasted `notes.pdf` gets the act's line, and no
    preview."""
    page = desktop(board, window, "/", "#kanban")
    page.keyboard.press("n")
    pasted(page, given("notes.pdf", "application/pdf", b"%PDF-1.7\n"))
    error = page.locator(f"{OVERLAY} .nt-error")
    expect(error).to_have_text(f"PDF is no image the board takes: {TAKES}.")
    expect(shots(page)).to_have_count(0)
    assert held(page) == 0
    pasted(page, given("image.png", "image/png", RED))
    expect(error).to_be_hidden()
    expect(shots(page)).to_have_count(1)


def test_the_images_and_words_stay_through_the_boards_refresh(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 7: while the overlay holds a screenshot, another task moves on the board,
    and the preview, the image the form posts and the words are still there."""
    page = desktop(board, window, "/", "#kanban")
    live(page)
    before = count_on(page)
    page.keyboard.press("n")
    words(page).fill(WORDS)
    pasted(page, given("image.png", "image/png", RED))
    expect(shots(page)).to_have_count(1)
    seed(board, "a-wait-while-the-overlay-is-open", "A new interview", waits=True)
    counts(page, before + 1)
    expect(page.locator(OPEN)).to_be_visible()
    expect(shots(page)).to_have_count(1)
    assert held(page) == 1
    expect(words(page)).to_have_value(WORDS)


def test_a_start_with_an_image_and_no_words_comes_back_with_the_line_and_the_draft(
    board: Board, window: OpenWindow
) -> None:
    """Criterion 11, the page's half: the start is refused, the overlay stands open on the
    same view with the words' line, and the screenshot stays; a close takes `new=open` out of
    the address."""
    page = desktop(board, window, "/waits", "#stage")
    before = tasks.every(board.state)
    page.keyboard.press("n")
    words(page).fill(" ¿¡ ")
    pasted(page, given("image.png", "image/png", RED))
    page.get_by_role("button", name="Start the task").click()
    page.wait_for_url(lambda url: "new=open" in url)
    assert urlsplit(page.url).path.endswith("/waits")
    expect(page.locator(OPEN)).to_be_visible()
    expect(page.locator(f"{OVERLAY} .act-note")).to_contain_text("Type a few words")
    expect(shots(page)).to_have_count(1)
    assert held(page) == 1
    expect(words(page)).to_have_value(" ¿¡ ")
    assert tasks.every(board.state) == before
    page.keyboard.press("Escape")
    expect(page.locator(OVERLAY)).to_be_hidden()
    assert "new" not in query(page)
    assert urlsplit(page.url).path.endswith("/waits")


def test_start_the_task_closes_the_overlay_and_the_new_task_shows_over_tasks(
    board: Board, window: OpenWindow
) -> None:
    """Criteria 8 and 13: the start closes the overlay and empties it, the new task's page
    opens over Tasks with its card in a column, and the screenshot is `media/image-1.png`,
    which the ask names."""
    page = desktop(board, window, "/", "#kanban")
    opened = len(board.terminal.openings)
    page.keyboard.press("n")
    words(page).fill(WORDS)
    pasted(page, given("image.png", "image/png", RED))
    page.get_by_role("button", name="Start the task").click()
    expect(page.locator("#panel")).to_be_visible()
    slug = page.locator("#panel").get_attribute("data-task")
    assert slug
    assert urlsplit(page.url).path.endswith(f"/tasks/{slug}")
    assert "in" not in query(page)
    expect(page.locator(OVERLAY)).to_be_hidden()
    expect(page.locator(f"#kanban #card-{slug}")).to_be_visible()
    assert len(board.terminal.openings) == opened + 1
    media = places.task_folder(board.state, slug) / "media"
    assert (media / "image-1.png").read_bytes() == RED
    assert "media/image-1.png" in board.record(slug).task.ask
    page.keyboard.press("n")
    expect(words(page)).to_have_value("")
    expect(shots(page)).to_have_count(0)
    assert held(page) == 0
