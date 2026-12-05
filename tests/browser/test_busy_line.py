"""The board's head says "You are busy since 08:00" while the owner's word on the machine is "busy"
(criterion 7 of `docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 4), in light
and dark, at a computer's width and a phone's, and it goes when the word is "back"."""

import os
from datetime import UTC, timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec
import pytest
from playwright.sync_api import expect

from browser.board_ui import in_screen, visit
from browser.chromium import DESKTOP, PHONE
from fixtures.board.moments import NOW
from lem.records.busy import Busy
from lem.store import busy

if TYPE_CHECKING:
    from browser.conftest import OpenWindow
    from browser.server import Board

# 08:00 of the afternoon's day on the clock of the server, which shows its local time.
EIGHT = NOW.astimezone().replace(hour=8, minute=0, second=0).astimezone(UTC)
HEAD = "You are busy since 08:00."
SAID = "Each question takes its recommended option until you type /lem back."


def said(board: Board, word: str, hours: int = 0) -> None:
    """The owner's word on the machine of the board, as `lem owner busy` writes it."""
    home = board.checkout.parent / "lem-home"
    at = EIGHT + timedelta(hours=hours)
    busy.said(
        home, msgspec.convert({"word": word, "at": at, "machine": "studio"}, Busy)
    )


@pytest.mark.parametrize("screen", (PHONE, DESKTOP), ids=("phone", "desktop"))
@pytest.mark.parametrize("theme", ("light", "dark"))
def test_the_head_says_since_when_the_owner_is_busy(
    board: Board, window: OpenWindow, screen: tuple[int, int], theme: str
) -> None:
    said(board, "busy")
    phone = screen == PHONE
    page = window(screen, phone=phone, dark=theme == "dark", scale=2).pages[0]
    page.clock.set_fixed_time(NOW)
    visit(page, f"{board.url}/")
    if phone:
        page.get_by_role("button", name="Open the menu").click()
    notice = page.locator("#notice-busy")
    expect(notice).to_be_visible()
    expect(notice.locator("b")).to_have_text(HEAD)
    expect(notice).to_contain_text(SAID)
    expect(notice).to_be_in_viewport(ratio=1)
    in_screen(notice, screen)
    shots = os.environ.get("BUSY_LINE_SHOTS")
    if shots:
        name = f"busy-line-{'phone' if phone else 'desktop'}-{theme}.png"
        page.locator("#side").screenshot(path=str(Path(shots) / name))
    said(board, "back", hours=4)
    expect(notice).to_have_count(0)
