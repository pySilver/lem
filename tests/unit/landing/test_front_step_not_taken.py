"""A step the server's run does not take goes to the session (criterion 7 of
`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, task 2): in the round that
the server's start line opens, `checks` is the server's, a review that is due is the session's,
and after the stop line of the run for its head each step left in the round is the session's. The
start of a feature or a part of one at the front is never the server's: its run lands neither."""

from msgspec.structs import replace

from lem.model.landing import begin, front_round, merge_front, taker
from lem.model.landing.feature_seen import Feature
from lem.model.owner import due
from unit.landing.front_line import (
    EXPORT,
    GIFT,
    REBASED,
    at,
    authorized,
    checked,
    front_look,
    in_round,
    rebased,
    stopped,
    waiting,
)
from unit.landing.merges import moved


def test_a_step_the_run_does_not_take_is_the_sessions() -> None:
    """`export-notes`, approved at 10:00, in the round the server began at 10:30 and rebased
    into `t2` at 10:31: its checks are the server's; when the review did not carry over the
    rebase, the review after the checks is its session's; and after the run stopped at 10:32
    on a step it does not take, the checks are its session's."""
    begun = in_round(authorized(waiting(EXPORT, at(10))), at(10, 30), line=begin.FRONT)
    checking = rebased(begun, at(10, 31))
    unreviewed = checked(rebased(begun, at(10, 31), carried=False), at(10, 35))
    halted = stopped(checking, merge_front.STOP_STEP, REBASED, at(10, 32))
    looks = [front_look(one) for one in (checking, unreviewed, halted)]
    found = [due.actor_of(look) for look in looks]
    assert found == [taker.SERVER, taker.SESSION, taker.SESSION]
    steps = [due.due_of(look) for look in looks]
    assert [one.step if one else None for one in steps] == ["checks", "read", "checks"]


def test_the_start_of_a_feature_or_a_part_at_the_front_is_its_sessions() -> None:
    """`export-notes`, approved at 10:00, holds the front on a base that moved since its
    checks, and is a feature (a part names it) or a part of the feature `gift-note`. The server's
    run lands neither (`fixed.FEATURE`, `fixed.PART`), so its start is the session's, on the
    board's rule, whose session's step gets the merge duty's wake, and on the rule the world
    gives `lem land run`."""
    record = authorized(waiting(EXPORT, at(10)))
    part = replace(record, task=replace(record.task, part_of=GIFT))
    look = front_look(record)
    feature = replace(look, basis=replace(look.basis, feature=True))
    looks = (feature, front_look(part))
    assert [due.actor_of(one) for one in looks] == [taker.SESSION, taker.SESSION]
    now = moved(front=EXPORT, feature=Feature())
    seen = front_round.of_world(now)
    assert not front_round.starts(record, seen)
    assert not front_round.starts(part, front_round.of_world(moved(front=EXPORT)))
