"""Read the parts of a task's panel that change with the screen: the header a phone folds, which
follows the task when GitHub closes its pull request, and a change of the criteria and a
before-and-after pair of wide pictures, each side by side on a computer and one under the other on
a phone, each picture opened large over the same page by a click."""

import struct
import zlib
from typing import TYPE_CHECKING

from playwright.sync_api import expect

from browser.board_ui import RECEIPT, STOCK, STREAM_WAIT, box, visit
from browser.chromium import DESKTOP, PHONE
from fakes.repo import git_env, run_git
from fixtures.board.moments import NOW
from lem.adapters.git_cli import GitCli
from lem.board.duties import context, forge
from lem.board.duties.memory import MEMORY
from lem.ports.forge_facts import Pull
from lem.store import places

if TYPE_CHECKING:
    import pytest

    from browser.conftest import OpenWindow
    from browser.server import Board

APPROVAL = "#approve-criteria"
# The before-and-after pair `media/form-before.png` and `media/form-after.png` in "What we are
# building".
PAIR = "#shots-form"
# A picture opened large over the board (PhotoSwipe, controllers/pictures.js).
LARGE = "#pictures-large .pswp"


def test_the_phone_folds_the_header_and_a_closed_pull_request_drops_the_task(
    board: Board,
    window: OpenWindow,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    phone = window(PHONE, phone=True).pages[0]
    visit(phone, board.task(RECEIPT), "#panel")
    head = phone.locator("#p-head")
    expect(head.locator(".p-fold")).to_have_attribute("aria-expanded", "false")
    expect(head.locator("#p-more")).to_be_hidden()
    head.locator(".p-fold").tap()
    expect(head.locator("#p-more")).to_be_visible()

    before = board.record(RECEIPT)
    landing = before.landing
    assert landing is not None and landing.pull is not None
    assert landing.proposed is not None and before.task.branch
    pull = landing.pull
    board.forge.pulls[pull.number] = Pull(
        number=pull.number,
        url=pull.url,
        title=pull.title,
        state="closed",
        head=landing.proposed.tip,
        head_ref=before.task.branch,
        base="main",
    )
    place = places.workspace(board.checkout)
    duty = context.Duty(
        name=board.checkout.name,
        here=context.bound(place, git_env(), board.checkout.parent / "lem-home"),
        now=NOW,
        kept=MEMORY.of(board.checkout),
    )
    origin = board.checkout.parent / "origin.git"
    run_git(board.checkout, "init", "--quiet", "--bare", str(origin))
    run_git(board.checkout, "remote", "add", "origin", str(origin))
    run_git(board.checkout, "push", "--quiet", "origin", "main")
    monkeypatch.setattr(
        GitCli, "origin_url", lambda *_: "https://github.com/acme/shop.git"
    )
    forge.tick(duty)
    assert board.record(RECEIPT).task.status == "dropped", duty.kept.problems
    expect(phone.locator("#p-head .pill")).to_contain_text(
        "Dropped", timeout=STREAM_WAIT
    )


def test_changed_criteria_stack_on_a_phone_and_sit_side_by_side_on_desktop(
    board: Board,
    window: OpenWindow,
) -> None:
    for screen in (PHONE, (1440, 900)):
        phone = screen == PHONE
        page = window(screen, phone=phone).pages[0]
        visit(page, board.task(STOCK, "/criteria"), APPROVAL)
        found = page.locator(APPROVAL)
        pairs = found.locator(".cf-pair.cf-changed > section")
        expect(pairs.get_by_role("heading", level=3)).to_have_text(
            ["Before · criterion 1", "Now · criterion 1"]
        )
        expect(pairs.first).to_contain_text('says "3 left"')
        expect(pairs.last).to_contain_text('says "Only 1 left"')
        x1, y1, w1, h1 = box(pairs.first)
        x2, y2, w2, _ = box(pairs.last)
        if phone:
            assert abs(x1 - x2) <= 1
            assert y2 >= y1 + h1 - 1
        else:
            assert abs(y1 - y2) <= 1
            assert x2 >= x1 + w1 - 1
        assert x1 >= 0 and x2 + w2 <= screen[0] + 1
        assert found.evaluate("card => card.scrollWidth <= card.clientWidth + 1")


def wide_picture() -> bytes:
    """A PNG of 1440 by 900 pixels, the width of a builder's screenshot of a computer."""
    width, height = DESKTOP
    rows = (b"\x00" + b"\xe8\xe8\xee" * width) * height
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


def test_a_pair_of_wide_pictures_sits_side_by_side_in_its_card_and_fits_a_phone(
    board: Board,
    window: OpenWindow,
) -> None:
    media = board.state / "tasks" / RECEIPT / "media"
    for side in ("before", "after"):
        (media / f"form-{side}.png").write_bytes(wide_picture())
    for screen in (PHONE, DESKTOP):
        phone = screen == PHONE
        context = window(screen, phone=phone)
        page = context.pages[0]
        visit(page, board.task(RECEIPT), PAIR)
        shot = page.locator(PAIR)
        links = shot.get_by_role("link")
        expect(links).to_have_count(2)
        shot.scroll_into_view_if_needed()
        page.wait_for_function(
            f"() => [...document.querySelectorAll('{PAIR} img')]"
            ".every(img => img.complete && img.naturalWidth === 1440)"
        )
        card_x, _, card_w, _ = box(page.locator("#building"))
        pictures = [box(shot.locator("img").nth(index)) for index in range(2)]
        for x, _, w, _ in pictures:
            assert x >= card_x and x + w <= card_x + card_w + 1, (screen, pictures)
        (x1, y1, w1, h1), (x2, y2, w2, _) = pictures
        if phone:
            assert y2 >= y1 + h1 - 1
        else:
            assert abs(y1 - y2) <= 1, pictures
            assert x2 >= x1 + w1 - 1
            assert max(w1, w2) <= card_w / 2, (card_w, pictures)
        for index, side in enumerate(("before", "after")):
            link = links.nth(index)
            expect(link).not_to_have_attribute("target", "_blank")
            href = link.evaluate("link => link.href")
            assert href.endswith(f"/media/form-{side}.png")
            opened = page.request.get(href)
            assert opened.ok and opened.body() == wide_picture()
            link.click()
            expect(page.locator(LARGE)).to_be_visible()
            assert len(context.pages) == 1
            page.keyboard.press("Escape")
            expect(page.locator(LARGE)).to_have_count(0)
