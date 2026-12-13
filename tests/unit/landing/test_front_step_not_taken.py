"""A step the server's run does not take goes to the session (criterion 7 of
`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, task 2): in the round that
the server's start line opens, `checks` is the server's, a review that is due is the session's,
and after the stop line of the run for its head each step left in the round is the session's."""

from lem.model.landing import begin, merge_front, taker
from lem.model.owner import due
from unit.landing.front_line import (
    EXPORT,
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
