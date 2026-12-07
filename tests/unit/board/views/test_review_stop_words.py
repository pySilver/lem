"""The board's words for the review's stop
(`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, task 3; criterion 4): the task waits
for the owner's answer, so its row, its card's state, its head and the picker say so, where any
other block of a stopped session keeps "Blocked"."""

from datetime import timedelta
from typing import TYPE_CHECKING

from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.addons.picker import words as picker_words
from lem.board.views import owed, standing
from lem.board.views.panel import heads
from lem.board.views.world import Seen
from lem.model.landing import review_stop
from lem.model.owner import verbs
from lem.records.holds import Blocked
from lem.records.landing.record import Landing
from lem.records.landing.review import Counts, Reviewed
from unit.board.views.small import live, world

if TYPE_CHECKING:
    from lem.model.owner.looks import Row

SLUG = "decision-pages-put-the-decision-first"


def attempt(number: int, must_fix: int) -> Reviewed:
    """Answered review attempt `number`, `number` minutes on, that left `must_fix`."""
    return Reviewed(
        attempt=number,
        tip="1" * 40,
        of="change",
        scope="whole",
        floor="round",
        kind="round",
        answered=("claude",),
        counts=Counts(must_fix=must_fix),
        at=MOMENT + timedelta(minutes=number),
    )


def stopped() -> Seen:
    """The task of PR 242 with its rounds of 11, 9 and 2 must-fix and the stop's hold."""
    made = record(SLUG, status="landing")
    reviews = (attempt(1, 11), attempt(2, 9), attempt(3, 2))
    landing = Landing(archived=reviews[:2], reviews=reviews[2:])
    held = review_stop.blocked(replace(made, landing=landing), reviews[-1].at)
    return Seen(record=held, session=live())


def blocked() -> Seen:
    """The same task, held by another block of its session."""
    seen = stopped()
    hold = Blocked(why="the export is blocked", fix="ask the owner", since=MOMENT)
    task = replace(seen.record.task, hold=hold)
    return replace(seen, record=replace(seen.record, task=task))


def row_of(seen: Seen) -> Row:
    """The task's row of a block, as `lem waiting` and the board list it."""
    rows = owed.of_task(world(seen), SLUG)
    return next(one for one in rows if one.kind == "blocked")


def test_criterion_4_the_stops_row_says_the_owner_answers_it() -> None:
    seen = stopped()
    task, landing = seen.record.task, seen.record.landing
    assert verbs.verb(row_of(seen), task, landing) == (
        "Answer the review's stop: repair once more, merge with the findings filed, or drop"
    )
    other = blocked()
    assert verbs.verb(row_of(other), other.record.task, landing) == (
        "Its session stopped: tell it what to do"
    )


def test_criterion_4_the_stopped_task_stands_as_waiting_for_the_owner() -> None:
    seen = stopped()
    rows = owed.of_task(world(seen), SLUG)
    placed = standing.standing(seen, rows)
    assert (placed.column, placed.label) == ("you", "Waits for you")
    other = blocked()
    assert standing.standing(other, owed.of_task(world(other), SLUG)).label == "Blocked"


def test_criterion_4_the_card_and_the_picker_name_the_owners_answer() -> None:
    assert heads.now_head(stopped()) == (
        "The review stopped it after rounds that kept leaving a must-fix: it waits for "
        "your answer"
    )
    assert heads.now_head(blocked()) == "Its session stopped: it waits for your word"
    assert picker_words.state_words(stopped().record.task) == "Waits for you"
    assert picker_words.state_words(blocked().record.task) == "Blocked"
