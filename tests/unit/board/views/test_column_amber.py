"""A folded column of Tasks keeps its amber sign (the task folded-column-keeps-amber-sign): a
column whose line or one of whose cards holds a part in the owner's amber says so, and its head
carries the amber dot, which board.css shows on a folded column only; a column with nothing in
amber says no such thing, and its head carries no dot."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from fakes.records import MOMENT
from fixtures.board import frame
from lem.board.inputs.page import Page
from lem.board.pages import render
from lem.board.views import tasks
from lem.records.holds import OwnerHold
from lem.records.landing.propose import Proposed
from lem.records.landing.record import Landing, Pull
from unit.board.pages.markup import Parsed
from unit.board.views import afternoon, small

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.inputs.tasks import Column, Tasks
    from lem.board.views.world import Seen, World
    from unit.board.pages.markup import Node

TIP = "a" * 40
BASE = "b" * 40
# The afternoon's task in Waits for you whose pull request is not green.
RECEIPT = "refund-line-on-receipt"
LABEL = "Something in the column is marked for you"
TITLE = f"{LABEL}: unfold it to see it"


def proposed(number: int, *, green: bool) -> Seen:
    """An open task whose pull request `number` is proposed, green or not, and whose merge the
    merge agent reads, so that it stands in Checks and review."""
    url = f"https://github.com/acme/shop/pull/{number}"
    landing = Landing(
        phase="open",
        pull=Pull(number=number, url=url, title="x"),
        proposed=Proposed(
            tip=TIP, base=BASE, green=green, who_acts="merger", at=MOMENT
        ),
    )
    made = small.task(f"pull-{number}", f"pull request {url}", status="open")
    return replace(made, record=replace(made.record, landing=landing))


def columns(world: World) -> dict[str, Column]:
    """The columns of the view Tasks of `world`, by their keys."""
    return {one.key: one for one in tasks.tasks(world).columns}


def heads(shown: Tasks) -> dict[str, Node]:
    """The head of each column of `shown`, as the board draws the page, every column folded."""
    folded = tuple(replace(one, folded=True) for one in shown.columns)
    page = Page(frame=frame.FRAME, tasks=replace(shown, columns=folded))
    root = Parsed(render.section("page.html", page)).root
    return {one.key: root.one(id_=f"col-head-{one.key}") for one in folded}


def test_checks_and_review_whose_line_says_one_not_green_is_amber() -> None:
    shown = columns(small.world(proposed(121, green=True), proposed(122, green=False)))
    checks = shown["checks"]
    assert [part.look for part in checks.line] == [None, "you"]
    assert checks.amber
    assert not shown["build"].amber


def test_waits_for_you_with_a_card_whose_chip_says_not_green_is_amber(
    tmp_path: Path,
) -> None:
    yours = columns(afternoon.world(tmp_path))["you"]
    assert yours.line == ()
    receipt = next(card for card in yours.cards if card.slug == RECEIPT)
    looks = [(chip.label, chip.look) for chip in receipt.chips]
    assert ("not green", "you") in looks
    assert yours.amber


def test_a_column_with_nothing_in_amber_is_not_amber() -> None:
    hold = OwnerHold(
        on="criteria", line="the criteria wait for the owner", since=MOMENT
    )
    shown = columns(
        small.world(
            proposed(124, green=True),
            small.task("gift-note", status="shaping", hold=hold),
            small.task("queued-one", status="queued"),
        )
    )
    assert shown["checks"].line
    assert shown["you"].cards
    assert shown["build"].line
    assert not [key for key, one in shown.items() if one.amber]


def test_the_head_of_an_amber_column_carries_the_dot_and_no_other_head_does(
    tmp_path: Path,
) -> None:
    drawn = heads(
        tasks.tasks(small.world(proposed(122, green=False), proposed(124, green=True)))
    )
    dot = drawn["checks"].one(cls="col-amber")
    assert dot.attrs["id"] == "col-amber-checks"
    assert dot.attrs["title"] == TITLE
    assert dot.attrs["aria-label"] == LABEL
    assert [key for key, head in drawn.items() if head.all(cls="col-amber")] == [
        "checks"
    ]
    yours = heads(tasks.tasks(afternoon.world(tmp_path)))["you"]
    assert yours.one(cls="col-amber").attrs["id"] == "col-amber-you"
