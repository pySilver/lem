"""The rows of what waits for the owner, from records and the look at the world: a breaker, his
criteria, an order and a merge, and who each is his for, and an open card of the release before,
which is no row (`main`: `tests/unit/test_board_model.py` `Breakers`)."""

from datetime import date, timedelta
from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.app.owner import briefs
from lem.model.landing.merge import MOVED
from lem.model.owner import merging, waiting
from lem.model.owner.looks import Look, Session
from lem.records.holds import (
    BreakerHold,
    OwnerHold,
    OwnerWait,
    ReleaseHold,
)
from lem.records.questions import Question
from lem.records.record import Record
from lem.store import tasks
from unit.landing.worlds import CRITERION
from unit.owner.looked import (
    gone,
    live,
    look,
    opened,
    proposed,
    read,
    seen,
)
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.base import Moment

NOW = MOMENT + timedelta(hours=1)


def rows(*looks: Look) -> list[tuple[str, str]]:
    return [(row.kind, row.key) for row in waiting.rows(looks, now=NOW)]


def held(on: OwnerWait, line: str = "the criteria wait for the owner") -> OwnerHold:
    return OwnerHold(on=on, line=line, since=MOMENT)


def test_a_breaker_is_one_row_and_stays_his_in_a_nights_task() -> None:
    hold = BreakerHold(number=2, since=MOMENT)
    breaker = look(status="building", hold=hold)
    night = look(status="building", hold=hold, night=date(2026, 11, 25))
    assert rows(breaker) == [("breaker", "breaker:gift-note:2")]
    assert rows(night) == [("breaker", "breaker:gift-note:2")]


def test_criteria_that_wait_for_his_yes_are_his_and_a_nights_go_on_without_him() -> (
    None
):
    criteria = look(status="shaping", hold=held("criteria"))
    night = look(
        "night-task", status="shaping", hold=held("criteria"), night=date(2026, 11, 25)
    )
    assert rows(criteria) == [("criteria", "held:gift-note")]
    assert rows(night) == []


def at(minutes: float) -> Moment:
    """A moment `minutes` after 10:00, the records' moment."""
    return MOMENT + timedelta(minutes=minutes)


def asking(slug: str = "report-dates", *, ended: Moment | None, **task: object) -> Look:
    """Task `slug` in its interview since 10:00, whose live session does not work and whose
    newest turn ended at `ended`."""
    hold = held("interview", "the interview waits for the owner")
    session = Session(live=True, since=MOMENT, ended=ended)
    return seen(look(slug, status="shaping", hold=hold, **task), session=session)


def test_an_order_that_names_no_task_stays_his_in_a_nights_task() -> None:
    night = date(2026, 11, 25)
    order = look(
        status="queued",
        hold=held("order", "the order waits for the owner"),
        night=night,
    )
    assert rows(order) == [("held", "held:gift-note")]


def test_a_new_criteria_approval_gives_the_merge_to_the_owner() -> None:
    ready = opened(proposed=proposed(), reads=(read("merge"),))
    assert merging.merge_wait(ready) == "merges"
    criteria = ready.record.task.criteria
    lines = (replace(CRITERION, text="The login works with a hardware key."),)
    approval = replace(
        criteria.approvals[-1], number=2, at=MOMENT, by="owner", criteria=lines
    )
    task = replace(
        ready.record.task,
        criteria=replace(
            criteria, approvals=(*criteria.approvals, approval), criteria=lines
        ),
    )
    changed = replace(ready, record=replace(ready.record, task=task))
    assert merging.merge_wait(changed) == "owner"
    found = waiting.rows((changed,), now=NOW)
    assert [(row.kind, row.why) for row in found] == [
        ("review", MOVED),
        ("merge", None),
    ]
    pull = briefs.entry_of(found[-1], changed)
    assert pull.green is False and pull.not_green == (MOVED,)


def test_a_queued_task_an_older_lem_stopped_needs_its_session_and_no_stop(
    tmp_path: Path,
) -> None:
    """The record holds the stop of an older Lem, and the store's read gives the task with no
    hold (`store/old_stop.py`): the server gave its turn, so its session's row is his, with no
    stop."""
    where = workspace(tmp_path / "shop")
    stopped = ReleaseHold(
        began="0.9.0", running="1.1.0", say="drop, then resume", since=MOMENT
    )
    made = record("last", status="queued", after=("first",), hold=stopped)
    tasks.create(where.state, replace(made, release="0.9.0"))
    found = Look(record=tasks.read(where.state, "last"))
    first = look("first", status="landed")
    turned = seen(found, session=gone(), turned=True)
    assert rows(first, turned) == [("session", "session:last")]


def test_an_open_card_of_the_release_before_is_no_row_and_its_record_still_reads() -> (
    None
):
    """A card question that `lem ask` put on the record stays there as that release wrote it,
    and waits for nobody: the session asks the owner again in his Inbox."""
    card = Question(
        id="card:gift-note:page-7",
        topic="card",
        question="which name?",
        options=("answered", "closed", "dismissed"),
        asked=MOMENT,
        meanwhile="Only this waits for the answer: the export.",
    )
    asking = look(status="building", questions=(card,))
    assert rows(seen(asking, session=live())) == []
    criteria = look(status="shaping", hold=held("criteria"), questions=(card,))
    assert rows(seen(criteria, session=live())) == [("criteria", "held:gift-note")]
    written = msgspec.json.encode(asking.record)
    assert msgspec.json.decode(written, type=Record).task.questions == (card,)
