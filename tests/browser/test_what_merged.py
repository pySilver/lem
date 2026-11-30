"""The list of what merged in the live board (criterion 6): the afternoon's typo that the merge
agent merged, made careful, waits in Waits for you as "Read what merged"; its Overview shows the
review the merge followed with "Seen"; a press of "Seen" ends the row, and the card stays."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace
from playwright.sync_api import expect

from browser.board_ui import visit
from browser.server import serve
from fixtures.board import beside
from fixtures.board.ended import FOOTER_READ
from lem.records.landing.record import Landing
from lem.store import places, tasks

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from browser.conftest import OpenWindow
    from browser.server import Board
    from lem.records.record import Record

SLUG = "footer-terms-typo"
REVIEW = "merge-review-footer-1-1-1.md"
RIGHT = "The footer says Terms and conditions, as its criterion asks."
TEXT = (
    f"Verdict: merge.\n\n{RIGHT}\n\n"
    "One note: the same typo may sit in the invoice's email footer; no test reads it.\n"
)
ROW = f"#wait-merged-{SLUG}"


def careful(record: Record) -> Record:
    """The typo's landing with a careful proposal, and a read whose review has its file."""
    landing = record.landing or Landing()
    proposed = landing.proposed
    assert proposed is not None
    read = replace(FOOTER_READ, why=RIGHT, review=REVIEW)
    changed = replace(landing, proposed=replace(proposed, careful=True), reads=(read,))
    return replace(record, landing=changed)


def lay(folder: Path) -> Path:
    """The afternoon, with the typo a careful change that the merge agent merged."""
    checkout = beside.lay(folder)
    state = places.state_of(checkout)
    record = tasks.read(state, SLUG)
    tasks.update(state, SLUG, careful, record.revision)
    beside.write(places.task_folder(state, SLUG) / REVIEW, TEXT)
    return checkout


@pytest.fixture
def merged_board(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Board]:
    with serve(tmp_path, monkeypatch, lay) as running:
        yield running


def test_seen_on_the_card_ends_the_row_of_what_merged(
    merged_board: Board, window: OpenWindow
) -> None:
    page = window().pages[0]
    visit(page, f"{merged_board.url}/waits", "#waits-list")
    row = page.locator(ROW)
    expect(row.locator(".wr-verb")).to_have_text("Read what merged")
    expect(row.locator(".wr-sub")).to_have_text(RIGHT)
    expect(row.get_by_role("button", name="Seen")).to_be_visible()

    visit(page, merged_board.task(SLUG, "?in=waits"), "#merge-review")
    card = page.locator("#merge-review")
    expect(card).to_contain_text("One note: the same typo")
    card.get_by_role("button", name="Seen").click()
    expect(page.locator("#panel .act-note").first).to_contain_text(
        "what merged no longer waits"
    )
    expect(page.locator("#merge-review")).to_contain_text("One note: the same typo")
    expect(
        page.locator("#merge-review").get_by_role("button", name="Seen")
    ).to_have_count(0)
    assert (merged_board.record(SLUG).landing or Landing()).seen is not None

    visit(page, f"{merged_board.url}/waits", "#waits-list")
    expect(page.locator(ROW)).to_have_count(0)
