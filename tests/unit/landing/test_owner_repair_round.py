"""The review round of the owner's repair at the merge (criterion 1 of
`docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md`, task 1): after his repair
the rounds and the silent attempts count again from its moment (`review_due.since`, which
`counted` and `silent_run` read), so that neither two rounds nor two silent attempts before it
skip the round of his repair; that round is a round at the least (`review_due.floor`); and the
run of rounds with a must-fix still counts across his repair (`review_run.stop`).

Each record is a task whose two rounds read the tip he asked to repair, `TIP` (`a1b2c3d`), and
whose builder of his repair committed `REPAIRED` (`e4f5a6b`) on top of it; the review is asked
of the world at that commit. Round 2 with a must-fix inside what the owner approved gets its fix
and round 3 before anything goes on to him, unless its fix builder ended it as out of scope
(`docs/plans/2026-12-18-repairs-carry-their-fix.md`, criteria 7 to 9, task 4)."""

from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from lem.model.landing import (
    green_reason,
    green_review,
    review,
    review_cover,
    review_due,
    review_run,
)
from lem.model.landing.world import Due, Held
from lem.records.landing.record import Landing
from lem.records.landing.review import Counts, Reviewed
from unit.landing.owner_repairs import REPAIRED, repair, repaired
from unit.landing.worlds import MOMENT, OTHER, PREPARED, REVIEWED, TIP, task, world

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.records.base import Moment
    from lem.records.record import Record

AT_REPAIR = world(tip=REPAIRED)
# Why the fix builder of round 2 made no edit and ended the round (criterion 8, decision 15).
OUT_OF_SCOPE = (
    "the fix of must-fix 2 would change criterion 3, which the owner approved"
)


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


def scoped(record: Record, number: int, why: str) -> Record:
    """`record` with round `number` ended as out of scope by its fix builder for the reason
    `why`, half a minute after that round, as the landing keeps it (`Landing.scope_ends`),
    read through the landing's JSON as Lem reads a record on disk."""
    raw = msgspec.to_builtins(landing_of(record))
    assert isinstance(raw, dict)
    moment = at(number) + timedelta(seconds=30)
    end = {"round": number, "why": why, "at": msgspec.to_builtins(moment)}
    written = msgspec.json.encode({**raw, "scope_ends": [end]})
    return replace(record, landing=msgspec.json.decode(written, type=Landing))


def round_three_due(record: Record) -> None:
    """Criterion 7: round 2 left a must-fix inside what he approved, so nothing goes on to him
    before round 3, at round 2's tip and at its fix's commit."""
    for tip in (TIP, OTHER):
        found = review.holds(record, world(tip=tip))
        assert isinstance(found, Due), (tip, found)
        assert found.step == review.STEP


def held_out_of_scope(record: Record) -> None:
    """Criterion 8: round 2 its fix builder ended as out of scope goes on to him not green,
    with that reason in the hold and the verdict."""
    held = review.holds(record, world())
    assert isinstance(held, Held), held
    assert OUT_OF_SCOPE in held.why
    left = landing_of(record)
    (verdict,) = green_review.fixes(left, left.reviews[-1], worded=False)
    assert verdict.text is not None
    assert OUT_OF_SCOPE in verdict.text


@pytest.mark.parametrize(
    ("why", "check"),
    [
        pytest.param(None, round_three_due, id="inside-what-he-approved"),
        pytest.param(OUT_OF_SCOPE, held_out_of_scope, id="out-of-scope"),
    ],
)
def test_round_two_s_must_fix_gets_round_three_unless_out_of_scope_then_his_repair_stops(
    why: str | None, check: Callable[[Record], None]
) -> None:
    """PR 431: rounds 1 and 2 left a must-fix. Each row checks its own criterion first: round
    3 is due when the must-fix is inside what he approved (criterion 7), and the request goes
    on to him not green with the reason of a round 2 ended as out of scope (criterion 8). Then
    his Repair at the merge call gets its round, and a third must-fix in a row stops
    (2026-12-14, 1 and 4)."""
    before = reviewed(attempt(1, 2), attempt(2, 1))
    ended = before if why is None else scoped(before, 2, why)
    check(ended)
    # A proposal from the previous release has one must-fix after two rounds.
    # The same review keeps that key until its fix needs a change of scope.
    left = landing_of(ended)
    last = left.reviews[-1]
    previous = green_reason.made(
        "must-fix", None, green_review.identity(last), facts=(1, True)
    )
    (current,) = green_review.fixes(left, last, worded=False)
    assert (current.key == previous.key) is (why is None)
    record = repaired(ended, repair(at(3)))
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
    not reviewed; after his repair the silent attempts count again from its moment. Two silent
    attempts after a round 2 that gets round 3 go on as not reviewed too."""
    before = reviewed(attempt(1, 0), attempt(2, None), attempt(3, None))
    assert review_due.silent_run(landing_of(before)) == review_due.SILENT_REVIEWS
    record = repaired(before, repair(at(4)))
    assert review_due.silent_run(landing_of(record)) == 0
    found = review.holds(record, AT_REPAIR)
    assert isinstance(found, Due), found
    assert found.step == review.STEP
    # criterion 9 of 2026-12-18: after a round 2 whose must-fix gets round 3, two silent
    # attempts still send the request on as not reviewed, in the hold and in the verdict
    quiet = reviewed(attempt(1, 2), attempt(2, 1), attempt(3, None), attempt(4, None))
    held = review.holds(quiet, AT_REPAIR)
    assert isinstance(held, Held), held
    assert held.why.startswith(review_cover.QUIET), held
    reasons = green_review.review(quiet, AT_REPAIR)
    assert [one.key.kind for one in reasons] == [green_review.UNREVIEWED]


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
