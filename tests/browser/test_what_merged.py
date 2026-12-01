"""What merged in the live board: the afternoon's typo that the merge agent merged, made careful,
is no row of Waits for you; it stands in Done, and its Overview shows the review the merge
followed, with no button."""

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


def test_a_careful_merge_stands_in_done_and_its_overview_shows_the_review(
    merged_board: Board, window: OpenWindow
) -> None:
    page = window().pages[0]
    visit(page, f"{merged_board.url}/waits", "#waits-list")
    expect(page.locator(f"#waits-list [data-task='{SLUG}']")).to_have_count(0)

    visit(page, f"{merged_board.url}/", "#kanban")
    expect(page.locator(f"#col-done #card-{SLUG}")).to_be_attached()

    visit(page, merged_board.task(SLUG), "#merge-review")
    card = page.locator("#merge-review")
    expect(card).to_contain_text(RIGHT)
    expect(card).to_contain_text("One note: the same typo")
    expect(card.locator("button, form")).to_have_count(0)
    assert (merged_board.record(SLUG).landing or Landing()).seen is None
