"""A task's explainer pages on the board
(`docs/plans/2026-12-13-one-current-explainer-on-the-panel.md`): the card Explainers on the
task's Overview, with one current page and every other page in a closed fold "Earlier pages (N)",
and the view of one page over the whole board at the address the questions and the Inbox messages
link to, with the page in the sandboxed frame of the raw route, the way back to the task, and
"Copy path" with the page's absolute path, at the Mac (criterion 4); the label "last proposal"
while a new round runs with no page yet (criterion 3); and each merge page at the time its record
says it was made (criterion 5). The board reads each record from the task's folder, so these
cases write the folder as Lem does."""

import json
import os
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

from msgspec.structs import replace

from fakes.records import record
from lem.records.landing.record import Landing
from lem.store import tasks
from unit.board.pages.markup import Node, Parsed

if TYPE_CHECKING:
    from pathlib import Path

    from starlette.testclient import TestClient

    from unit.board.service.given import Board

SLUG = "gift-note-in-export"
TASK = f"/studio/shop/tasks/{SLUG}"
TIP = "a1b2c3d4e5f60718293a4b5c6d7e8f9012345678"
# The tip of round 2, proposed after `TIP`.
LATER = "b2c3d4e5f60718293a4b5c6d7e8f9012345678a1"
# A moment the merge pages are made around, on another day than the page's.
DAY = datetime(2026, 12, 6, 8, 0, tzinfo=UTC)
LAST = "last proposal"


def page(title: str) -> str:
    """An explainer page with its title."""
    return (
        f"<!doctype html><html><head><title>{title}</title></head><body>x</body></html>"
    )


def written(path: Path, title: str, at: datetime) -> None:
    """The page `title` at `path`, its file last changed at `at`."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(page(title), encoding="utf-8")
    os.utime(path, (at.timestamp(), at.timestamp()))


def merge_page(folder: Path, tip: str, turn: int, at: datetime) -> Path:
    """The merge page of `tip` made at `at` in the landing's round `turn`, with its record
    beside it as `lem land explainer` writes it, the page's file changed at `at`; its path."""
    path = folder / tip / "explainer.html"
    written(path, f"Round {turn}", at)
    made = {"tip": tip, "made": True, "at": at.isoformat(), "round": turn}
    (folder / tip / "explainer.json").write_text(json.dumps(made), "utf-8")
    return path


def folder_of(board: Board, *, status: str = "queued", turn: int = 1) -> Path:
    """The `explainer/` folder of the task, made with its `status` and its landing's round
    `turn`."""
    made = record(SLUG, status=status)
    tasks.create(board.state, replace(made, landing=Landing(round=turn)))
    return board.state / "tasks" / SLUG / "explainer"


def seen(client: TestClient, href: str, headers: dict[str, str] | None = None) -> Node:
    """The page at `href`, parsed, which the board answers."""
    answer = client.get(href, headers=headers)
    assert answer.status_code == 200, (href, answer.text)
    return Parsed(answer.text).root


def card_of(client: TestClient) -> Node:
    """The card Explainers of the task's Overview."""
    return seen(client, TASK).one(id_="explainers")


def titled(card: Node, title: str) -> Node:
    """The row of the card whose page is `title`."""
    [found] = [
        one for one in card.all(cls="ex-row") if one.one(cls="ex-open").words() == title
    ]
    return found


def tags(row: Node) -> list[str]:
    """The tags of `row`: its label, when it has one, then what its page is for."""
    return [one.words() for one in row.all(cls="tag")]


def test_criterion_4_one_current_page_the_others_in_a_closed_fold_and_a_click_opens_one(
    board: Board,
) -> None:
    folder = folder_of(board)
    # An entity of a `<title>` shows decoded.
    interview = "The interview &amp; its notes"
    written(folder / "interview-1.html", interview, DAY - timedelta(minutes=50))
    written(folder / "criteria-1.html", "The criteria", DAY - timedelta(minutes=40))
    merge_page(folder, TIP, 1, DAY - timedelta(minutes=30))
    merge_page(folder, LATER, 2, DAY - timedelta(minutes=20))
    written(folder / "notes.html", "No explainer", DAY)
    client = board.main()
    card = card_of(client)
    folds = card.all(tag="details")
    assert len(folds) == 1, "every page in one list, none current"
    fold = folds[0]
    assert "open" not in fold.attrs
    assert fold.one(tag="summary").words().endswith("(3)")
    shown = [one.one(cls="ex-open").words() for one in card.all(cls="ex-row")]
    folded = [one.one(cls="ex-open").words() for one in fold.all(cls="ex-row")]
    assert shown == ["Round 2", "Round 1", "The criteria", "The interview & its notes"]
    assert folded == shown[1:]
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


def test_criterion_3_while_a_new_round_has_no_page_yet_the_last_one_shows_as_last_proposal(
    board: Board,
) -> None:
    # The record as `lem land start` leaves it at round 2's start: the task `landing`.
    folder = folder_of(board, status="landing", turn=2)
    written(folder / "criteria-1.html", "The criteria", DAY - timedelta(minutes=60))
    merge_page(folder, TIP, 1, DAY - timedelta(minutes=30))
    client = board.main()
    card = card_of(client)
    current = card.all(cls="ex-row")[0]
    assert (current.one(cls="ex-open").words(), tags(current)) == (
        "Round 1",
        [LAST, "merge"],
    )
    folded = card.all(tag="details")
    assert len(folded) == 1, "every page in one list, none current"
    assert current not in folded[0].all()
    merge_page(folder, LATER, 2, DAY - timedelta(minutes=5))
    card = card_of(client)
    assert tags(titled(card, "Round 2")) == ["merge"]
    assert tags(titled(card, "Round 1")) == ["merge"]


def test_criterion_5_a_merge_page_shows_the_time_it_was_made_not_its_files(
    board: Board,
) -> None:
    folder = folder_of(board)
    made = datetime(2026, 12, 6, 6, 19, 47, tzinfo=UTC)
    changed = made + timedelta(minutes=65)
    # The quiz of "Check your read" is written into the page after it was made.
    path = merge_page(folder, TIP, 1, made)
    os.utime(path, (changed.timestamp(), changed.timestamp()))
    plain = made - timedelta(minutes=50)
    written(folder / "criteria-1.html", "The criteria", plain)
    card = card_of(board.main())
    merge_when = titled(card, "Round 1").one(cls="ex-for").words()
    assert made.astimezone().strftime("%H:%M") in merge_when
    assert changed.astimezone().strftime("%H:%M") not in merge_when
    criteria_when = titled(card, "The criteria").one(cls="ex-for").words()
    assert plain.astimezone().strftime("%H:%M") in criteria_when
