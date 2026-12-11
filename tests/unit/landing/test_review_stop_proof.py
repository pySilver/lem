"""The review run and its stop, using review records the release before can write.

Each proof runs on the base as well. It calls the rule or the review record write, without
imports of the commands that restore the hold or apply the owner's answers.
"""

from datetime import timedelta

import msgspec
from msgspec.structs import replace

from lem.app.landing import review_changes
from lem.model.landing import phases
from lem.model.landing.careful import Edits
from lem.records.holds import Blocked
from lem.records.landing.record import Landing
from lem.records.landing.review import Counts, Reviewed
from lem.records.record import Record
from unit.landing.worlds import MOMENT, PREPARED, REVIEWED, task, world


def reviewed(attempt: int, minute: int, count: int | None) -> Reviewed:
    """The record of one attempt, or the silent attempt when `count` is None."""
    return replace(
        REVIEWED,
        attempt=attempt,
        answered=() if count is None else REVIEWED.answered,
        counts=Counts(must_fix=count or 0),
        findings=(),
        to_file=(),
        at=MOMENT + timedelta(minutes=minute),
    )


def test_the_third_round_after_a_start_over_stops_the_landing() -> None:
    archived = (reviewed(1, 1, 11), reviewed(2, 2, 9))
    before = task(**{**PREPARED, "archived": archived, "reviews": ()})
    assert before.task.hold is None
    third = reviewed(1, 3, 2)
    after = review_changes.recorded(before, review=third, world=world(), edits=Edits())
    assert (after.landing or Landing()).reviews == (third,)
    hold = after.task.hold
    assert isinstance(hold, Blocked)
    assert hold.why.endswith("11, 9, 2")
    assert phases.due(after, world()).step == "wait"


def test_a_clean_round_ends_the_run_across_a_start_over() -> None:
    from lem.model.landing import review_run

    # Attempt numbers start again after a start-over. The run follows review order.
    landing = Landing(
        archived=(reviewed(1, 1, 4), reviewed(2, 2, 0), reviewed(3, 3, 2)),
        reviews=(reviewed(1, 4, 1),),
    )
    assert [(one.number, one.must_fix) for one in review_run.numbered(landing)] == [
        (1, 4),
        (2, 0),
        (3, 2),
        (4, 1),
    ]
    assert [(one.number, one.must_fix) for one in review_run.run(landing)] == [
        (3, 2),
        (4, 1),
    ]
    assert review_run.stop(landing) is None


def test_a_silent_attempt_neither_counts_nor_ends_the_run() -> None:
    reviews = (reviewed(1, 1, 3), reviewed(2, 2, 2))
    before = task(**{**PREPARED, "reviews": reviews})
    silent = review_changes.recorded(
        before, review=reviewed(3, 3, None), world=world(), edits=Edits()
    )
    assert silent.task.hold is None
    after = review_changes.recorded(
        silent, review=reviewed(4, 4, 1), world=world(), edits=Edits()
    )
    hold = after.task.hold
    assert isinstance(hold, Blocked)
    assert hold.why == (
        "the review stopped the task at round 3, after 3 rounds in a row "
        "with a must-fix: 3, 2, 1"
    )
    assert phases.due(after, world()).step == "wait"


def test_the_landing_keeps_its_review_count_after_an_update() -> None:
    archived = (reviewed(1, 1, 11), reviewed(2, 2, 9))
    previous = task(
        **{**PREPARED, "archived": archived, "reviews": (reviewed(1, 3, 2),)}
    )
    written = msgspec.json.encode(replace(previous, release="0.4.27"))
    # The release before wrote counts without the list of findings or the owner's answer.
    assert b'"answers"' not in written
    assert b'"must"' not in written
    read = msgspec.json.decode(written, type=Record)
    due = phases.due(read, world())
    assert due.step == "stop"
    assert "round 3" in due.why
    assert "11, 9, 2" in due.why
