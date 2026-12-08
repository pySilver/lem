"""A task's explainer pages on the board (criteria 7 and 10 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`): the list Explainers on the task's Overview,
and the view of one page over the whole board at the address the questions and the Inbox
messages link to, with the page in the sandboxed frame of the raw route, the way back to the
task, and "Copy path" with the page's absolute path, at the Mac and through the door."""

import json
from typing import TYPE_CHECKING

import pytest

from fakes.records import record
from lem.store import tasks
from unit.board.pages.markup import Node, Parsed
from unit.board.service.given import DOOR, MAC, MAIN, OWNER

if TYPE_CHECKING:
    from pathlib import Path

    from starlette.testclient import TestClient

    from unit.board.service.given import Board

SLUG = "gift-note-in-export"
TASK = f"/studio/shop/tasks/{SLUG}"
TIP = "a1b2c3d4e5f60718293a4b5c6d7e8f9012345678"
# The record of a merge page as Lem 0.4.26 wrote it, with no `round`.
OLD_RECORD = {"tip": TIP, "at": "2026-12-06T10:00:00Z", "made": True}
AT_THE_DOOR = {"Host": f"{MAC}:{DOOR}", "Tailscale-User-Login": OWNER}


def page(title: str) -> str:
    """An explainer page with its title."""
    return (
        f"<!doctype html><html><head><title>{title}</title></head><body>x</body></html>"
    )


def made(board: Board) -> Path:
    """The task with the pages of its interview and its criteria, and the merge page of Lem
    0.4.26; its folder."""
    tasks.create(board.state, record(SLUG))
    folder = board.state / "tasks" / SLUG / "explainer"
    (folder / TIP).mkdir(parents=True)
    (folder / "interview-1.html").write_text(page("The interview"), encoding="utf-8")
    (folder / "criteria-1.html").write_text(page("The criteria"), encoding="utf-8")
    merge = folder / TIP / "explainer.html"
    merge.write_text(page("The merge &amp; its tip"), encoding="utf-8")
    (folder / TIP / "explainer.json").write_text(json.dumps(OLD_RECORD), "utf-8")
    (folder / "notes.html").write_text(page("No explainer"), encoding="utf-8")
    return folder


def seen(client: TestClient, href: str, headers: dict[str, str] | None = None) -> Node:
    """The page at `href`, parsed, which the board answers."""
    answer = client.get(href, headers=headers)
    assert answer.status_code == 200, (href, answer.text)
    return Parsed(answer.text).root


def test_criterion_7_the_overview_lists_the_explainers_and_a_click_opens_one_over_the_board(
    board: Board,
) -> None:
    folder = made(board)
    client = board.main()
    card = seen(client, TASK).one(id_="explainers")
    assert card.one(tag="h2").words() == "Explainers 3"
    rows = [
        (one.one(cls="ex-open").words(), one.one(cls="tag").words())
        for one in card.all(cls="ex-row")
    ]
    assert sorted(rows) == [
        ("The criteria", "criteria"),
        ("The interview", "interview"),
        ("The merge & its tip", "merge"),
    ]
    links = {one.words(): one.attrs for one in card.all(cls="ex-open")}
    href = str(links["The criteria"]["href"])
    assert href == f"{TASK}/explainer/criteria-1.html"
    assert links["The criteria"]["data-turbo"] == "false"
    view = seen(client, href)
    assert view.one(tag="h1").words() == "The criteria"
    frame = view.one(cls="ex-frame")
    assert frame.attrs["src"] == f"{TASK}/raw/explainer/criteria-1.html"
    assert "allow-scripts" in str(frame.attrs["sandbox"])
    raw = client.get(f"{TASK}/raw/explainer/criteria-1.html")
    assert raw.status_code == 200
    assert raw.headers["content-security-policy"].startswith("sandbox")
    assert view.one(cls="ex-back").attrs["href"] == TASK
    copy = view.one(cls="copy")
    assert copy.attrs["data-copy-text-value"] == str(folder / "criteria-1.html")
    assert copy.one(cls="copy-label").words() == "Copy path"


def test_the_address_the_questions_link_to_opens_the_view_at_the_mac_and_through_the_door(
    opened: Board,
) -> None:
    # Imported here, so that the tests of criteria 7 and 10, which do not call it, reach the
    # board's route on a base that lacks the module.
    from lem.model.task.explainer_address import address

    folder = made(opened)
    local = address(
        f"http://127.0.0.1:{MAIN}", "studio", "shop", SLUG, "criteria-1.html"
    )
    at_the_mac = seen(opened.main(), local)
    tailnet = address(f"https://{MAC}", "studio", "shop", SLUG, "criteria-1.html")
    through_the_door = seen(
        opened.door(), tailnet.removeprefix(f"https://{MAC}"), AT_THE_DOOR
    )
    for view in (at_the_mac, through_the_door):
        copy = view.one(cls="copy")
        assert copy.attrs["data-copy-text-value"] == str(folder / "criteria-1.html")


def test_criterion_10_the_merge_page_of_lem_0_4_26_opens_from_the_list(
    board: Board,
) -> None:
    folder = made(board)
    view = seen(board.main(), f"{TASK}/explainer/{TIP}/explainer.html")
    assert view.one(tag="h1").words() == "The merge & its tip"
    assert view.one(cls="tag").words() == "merge"
    copy = view.one(cls="copy")
    assert copy.attrs["data-copy-text-value"] == str(folder / TIP / "explainer.html")


def test_the_way_back_opens_the_task_over_the_view_it_came_from(board: Board) -> None:
    made(board)
    view = seen(board.main(), f"{TASK}/explainer/criteria-1.html?in=waits")
    assert view.one(cls="ex-back").attrs["href"] == f"{TASK}?in=waits"
    other = seen(board.main(), f"{TASK}/explainer/criteria-1.html?in=elsewhere")
    assert other.one(cls="ex-back").attrs["href"] == TASK


@pytest.mark.parametrize(
    "path",
    [
        "notes.html",
        "criteria-2.html",
        f"{TIP}/explainer.json",
        "../task.json",
        ".hidden/explainer.html",
        "criteria-1.md",
    ],
)
def test_a_name_that_is_no_explainer_page_there_is_not_found(
    board: Board, path: str
) -> None:
    made(board)
    assert board.main().get(f"{TASK}/explainer/{path}").status_code == 404
    unknown = board.main().get(
        "/studio/shop/tasks/no-such-task/explainer/criteria-1.html"
    )
    assert unknown.status_code == 404
