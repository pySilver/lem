"""The line under each column's name on the view Tasks (`board/views/column_line.py`), case by
case: criterion 2's five cases and criterion 3's pull request that is not green, each a call of
the view on a small world of the tasks the case names."""

from datetime import timedelta
from typing import TYPE_CHECKING

from msgspec.structs import replace

from fakes.records import MOMENT
from lem.board.inputs.tasks import Said
from lem.board.views import tasks
from lem.records.holds import OwnerHold
from lem.records.landing.propose import Proposed
from lem.records.landing.record import Landing, Pull
from unit.board.views.small import NOW, task, world

if TYPE_CHECKING:
    from datetime import datetime

    from lem.board.inputs.tasks import Column
    from lem.board.views.world import Seen
    from lem.records.task import Status

TIP = "a" * 40
BASE = "b" * 40


def column(key: str, *seen: Seen) -> Column:
    """The column `key` of the view Tasks of the world of `seen`."""
    found = tasks.tasks(world(*seen)).columns
    return next(one for one in found if one.key == key)


def some(
    count: int, status: Status, prefix: str, since: datetime = MOMENT
) -> list[Seen]:
    """`count` tasks of `status` since `since`, each with a slug of its own."""
    return [
        task(f"{prefix}-{number}", status=status, since=since)
        for number in range(count)
    ]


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
    made = task(f"pull-{number}", f"pull request {url}", status="open")
    return replace(made, record=replace(made.record, landing=landing))


def test_case_1_building_with_one_at_work_and_three_queued() -> None:
    building = column(
        "build", *some(1, "building", "works"), *some(3, "queued", "waits")
    )
    assert building.total == 4
    assert building.line == (Said(words="1 at work"), Said(words="3 queued"))


def test_case_2_building_with_two_at_work_and_none_queued_leaves_the_queue_out() -> (
    None
):
    building = column("build", *some(2, "building", "works"))
    assert building.total == 2
    assert building.line == (Said(words="2 at work"),)


def test_case_3_checks_and_review_counts_its_one_open_green_pull_request() -> None:
    checks = column("checks", *some(6, "landing", "checked"), proposed(121, green=True))
    assert checks.total == 7
    assert checks.line == (Said(words="1 pull request open, green"),)


def test_case_4_done_counts_the_tasks_landed_today_on_the_pages_clock() -> None:
    yesterday = NOW - timedelta(days=1)
    done = column(
        "done",
        *some(14, "landed", "today", since=NOW),
        *some(14, "landed", "yesterday", since=yesterday),
    )
    assert done.total == 28
    assert done.line == (Said(words="14 landed today"),)


def test_case_5_waits_for_you_has_no_line() -> None:
    hold = OwnerHold(
        on="criteria", line="the criteria wait for the owner", since=MOMENT
    )
    yours = column("you", task("gift-note", status="shaping", hold=hold))
    assert yours.total == 1
    assert yours.line == ()


def test_criterion_3_a_pull_request_that_is_not_green_is_amber_beside_the_green_one() -> (
    None
):
    checks = column("checks", proposed(121, green=True), proposed(122, green=False))
    assert checks.line == (
        Said(words="1 pull request open, green"),
        Said(words="1 not green", look="you"),
    )


def test_with_no_green_pull_request_the_not_green_ones_say_what_they_are_in_amber() -> (
    None
):
    checks = column("checks", proposed(122, green=False), proposed(123, green=False))
    assert checks.line == (Said(words="2 pull requests open, not green", look="you"),)


def test_a_column_whose_parts_count_no_task_has_no_line() -> None:
    checked = some(2, "landing", "checked")
    assert column("checks", *checked).line == ()
    assert column("build").line == ()
    assert column("done", task("why", status="answered", since=NOW)).line == ()
