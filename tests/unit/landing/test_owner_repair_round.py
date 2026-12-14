"""The review round of the owner's repair at the merge (criterion 1 of
`docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md`, task 1): after his repair
the rounds and the silent attempts count again from its moment (`review_due.since`, which
`counted` and `silent_run` read), so that neither two rounds nor two silent attempts before it
skip the round of his repair; that round is a round at the least (`review_due.floor`); and the
run of rounds with a must-fix still counts across his repair (`review_run.stop`).

Each record is a task whose two rounds read the tip he asked to repair, `TIP` (`a1b2c3d`), and
whose builder of his repair committed `REPAIRED` (`e4f5a6b`) on top of it; the review is asked
of the world at that commit."""

from datetime import timedelta
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing import review, review_due, review_run
from lem.model.landing.world import Due, Held
from lem.records.landing.review import Counts, Reviewed
from unit.landing.owner_repairs import REPAIRED, repair, repaired
from unit.landing.worlds import MOMENT, PREPARED, REVIEWED, task, world

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.landing.record import Landing
    from lem.records.record import Record

AT_REPAIR = world(tip=REPAIRED)


def at(minute: int) -> Moment:
    """The moment `minute` minutes after the fixtures' moment."""
    return MOMENT + timedelta(minutes=minute)


def attempt(minute: int, must_fix: int | None) -> Reviewed:
    """The review attempt of minute `minute`, which left `must_fix`; None for an attempt that
    no source answered."""
    if must_fix is None:
        return replace(
            REVIEWED,
            attempt=minute,
            answered=(),
            findings=(),
            counts=Counts(),
            to_file=(),
            at=at(minute),
        )
    return replace(
        REVIEWED, attempt=minute, counts=Counts(must_fix=must_fix), at=at(minute)
    )


def reviewed(*attempts: Reviewed) -> Record:
    """The task whose landing holds `attempts`, a new round at the repair's commit."""
    return task(**{**PREPARED, "round": 2, "filed": (), "reviews": attempts})


def landing_of(record: Record) -> Landing:
    """The landing of `record`; a case fails on a record with none."""
    assert record.landing is not None
    return record.landing


def test_after_two_rounds_his_repair_gets_its_round_and_a_third_must_fix_stops() -> (
    None
):
    """The story of criteria 1 and 4: rounds 1 and 2 each left a must-fix, the request went
    to him not green, and he answered the merge call with Repair. Round 3 is due for the
    repair's commit, which the two rounds before it do not refuse; when it leaves a must-fix
    too, it is the third in a row, and the review's stop holds."""
    before = reviewed(attempt(1, 2), attempt(2, 1))
    # with no repair of his, the two rounds send the request on to him, as today
    assert isinstance(review.holds(before, AT_REPAIR), Held)
    record = repaired(before, repair(at(3)))
    found = review.holds(record, AT_REPAIR)
    assert isinstance(found, Due), found
    assert found.step == review.STEP
    landing = landing_of(record)
    assert review_due.counted(landing) == ()
    third = replace(REVIEWED, attempt=4, tip=REPAIRED, counts=Counts(must_fix=1))
    stopped = replace(landing, reviews=(*landing.reviews, replace(third, at=at(4))))
    assert review_run.stop(stopped) == review_run.Stop(round=3, counts=(2, 1, 1))


def test_two_silent_attempts_before_his_repair_do_not_skip_its_round() -> None:
    """Round 1 answered, then two attempts no source answered, and the request went to him
    not reviewed; after his repair the silent attempts count again from its moment."""
    before = reviewed(attempt(1, 0), attempt(2, None), attempt(3, None))
    assert review_due.silent_run(landing_of(before)) == review_due.SILENT_REVIEWS
    record = repaired(before, repair(at(4)))
    assert review_due.silent_run(landing_of(record)) == 0
    found = review.holds(record, AT_REPAIR)
    assert isinstance(found, Due), found
    assert found.step == review.STEP


def test_the_rounds_count_from_the_newest_of_his_repair_and_the_fronts_stop() -> None:
    """A stop of the server's run of the front at minute 2, his repair at minute 5: the
    rounds and the silent attempts that the limits count are those after his repair, the
    newer of the two marks, and those after it still count."""
    first, second, third = attempt(1, 0), attempt(3, 0), attempt(6, 0)
    record = repaired(reviewed(first, second, third), repair(at(5)))
    landing = landing_of(record)
    assert review_due.counted(landing, at(2)) == (third,)
    quiet_before = replace(landing, reviews=(first, attempt(3, None), attempt(4, None)))
    assert review_due.silent_run(quiet_before, at(2)) == 0
    quiet_after = replace(landing, reviews=(first, attempt(6, None), attempt(7, None)))
    assert review_due.silent_run(quiet_after, at(2)) == review_due.SILENT_REVIEWS


def test_after_his_repair_the_review_is_a_round_at_the_least() -> None:
    """The story of criterion 1: rounds 1 and 2 left no must-fix, so one read was the floor;
    the review after his repair, a must-fix he named, is a round at the least."""
    before = reviewed(attempt(1, 0), attempt(2, 0))
    assert review_due.floor(before, ()).kind == "read"
    record = repaired(before, repair(at(3)))
    assert review_due.floor(record, ()).kind == "round"
