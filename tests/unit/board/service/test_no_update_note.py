"""A newer install replaces Lem's server at once, with no note of its own: the board's pages
hold no update note, a start writes no update record, and the server has no address for one."""

from typing import TYPE_CHECKING

from lem.board import workspaces
from unit.board.service.given import HOST, MAIN, made, workspace_at

if TYPE_CHECKING:
    from pathlib import Path

# The address and the record of the note that Lem 0.4.22 and the releases before it kept.
ADDRESS = "/api/server/update"
RECORD = "serve-update.json"
MAIN_PAGE = {"Origin": f"http://127.0.0.1:{MAIN}"}


def test_the_board_page_and_the_workspaces_page_hold_no_update_note(
    tmp_path: Path,
) -> None:
    board = made(tmp_path, None)
    workspaces.noted(board.home, workspace_at(tmp_path / "desk"))
    with board.main() as client:
        listed = client.get("/")
        page = client.get(f"/{HOST}/shop/")
    assert "Workspaces · Lem" in listed.text
    for shown in (listed, page):
        assert shown.status_code == 200
        assert 'data-controller="update"' not in shown.text
        assert "board-update" not in shown.text


def test_a_start_writes_no_update_record_and_the_server_has_no_address_for_one(
    tmp_path: Path,
) -> None:
    board = made(tmp_path, None)
    with board.main() as client:
        assert client.get(f"/{HOST}/shop/").status_code == 200
        asked = client.get(ADDRESS)
        taken = client.post(ADDRESS, headers=MAIN_PAGE)
    assert asked.status_code == 404
    # The addresses no page has (`aliases.py`) take every path for a GET only: a POST is 405.
    assert taken.status_code == 405
    assert not (board.home / RECORD).exists()
