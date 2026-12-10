"""The board's words for the review's stop
(`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, task 3; criterion 4): the task waits
for the owner's answer, so its row, its card's state, its head and the picker say so, where any
other block of a stopped session keeps "Blocked"."""

from typing import TYPE_CHECKING

from fakes.records import MOMENT, record
from lem.addons.picker import words as picker_words
from lem.board.views import owed, standing
from lem.board.views.panel import heads
from lem.board.views.world import Seen
from lem.model.owner import verbs
from lem.records.holds import Blocked
from unit.board.views.small import live, world

if TYPE_CHECKING:
    from lem.model.owner.looks import Row

SLUG = "decision-pages-put-the-decision-first"


def stopped() -> Seen:
    """The task of PR 242 after the review's stop put a hold on its record."""
    hold = Blocked(
        why=(
            "the review stopped the task at round 3, after 3 rounds in a row "
            "with a must-fix: 11, 9, 2"
        ),
        fix="ask the owner",
        since=MOMENT,
    )
    return Seen(record=record(SLUG, status="landing", hold=hold), session=live())


def blocked() -> Seen:
    """The same task, held by another block of its session."""
    hold = Blocked(why="the export is blocked", fix="ask the owner", since=MOMENT)
    return Seen(record=record(SLUG, status="landing", hold=hold), session=live())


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
