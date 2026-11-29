"""A click on a file of the tab Artifacts shows that file (decision 9 of the task
`board-card-opens-at-once`, the owner's report of 2026-11-29): each file's address ends in a slash so
that Turbo visits it (`board/views/artifacts/addresses.py`, `tab_href`), and the panel drawn at that
address chooses the file it names, not the tab's first."""

from typing import TYPE_CHECKING

import pytest

from lem.board.pages.viewer import file_of
from unit.board.acts.acts import SLUG, made
from unit.board.pages.markup import Node, Parsed

if TYPE_CHECKING:
    from unit.board.acts.conftest import Board

FILES = ("brief.md", "breaker-1.md")


def selected_in(tab: Node) -> str | None:
    """The file the tab's list marks as shown."""
    marked = [link for link in tab.all(cls="a-doc") if link.has("sel")]
    assert len(marked) == 1, marked
    return marked[0].attrs["title"]


def tab_at(board: Board, address: str) -> Node:
    """The task's tab Artifacts at `address`, as a click in the panel draws it."""
    answer = board.client.get(address, headers={"Turbo-Frame": "task"})
    assert answer.status_code == 200, answer.text
    return Parsed(answer.text).root


@pytest.mark.parametrize(
    ("named", "file"),
    [
        ("breaker-1.md/", "breaker-1.md"),
        ("media/a b.png/", "media/a b.png"),
        ("breaker-1.md", "breaker-1.md"),
        (None, None),
    ],
)
def test_the_viewer_takes_the_slash_off_the_file_an_address_names(
    named: str | None, file: str | None
) -> None:
    assert file_of(named) == file


def test_a_click_on_a_file_that_is_not_shown_shows_that_file(board: Board) -> None:
    made(board)
    folder = board.state / "tasks" / SLUG
    for name in FILES:
        (folder / name).write_text(f"# {name}\n\nIts words.\n", encoding="utf-8")
    tab = tab_at(board, f"{board.base}/tasks/{SLUG}/artifacts")
    selected = selected_in(tab)
    links = {link.attrs["title"]: link.attrs["href"] for link in tab.all(cls="a-doc")}
    other = next(path for path in FILES if path != selected)
    href = links[other]
    assert href is not None
    assert href.endswith(f"/artifacts/{other}/")
    clicked = tab_at(board, href)
    assert selected_in(clicked) == other
    assert clicked.one(cls="av-title").words() != tab.one(cls="av-title").words()
