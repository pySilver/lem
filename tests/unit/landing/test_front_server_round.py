"""The server takes the steps of the front's run on a moved base (criterion 1 of
`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, task 2): for the task that
holds the front with the owner's approval standing, the `start` on a base that moved since its
checks is the server's, and so is each step of the round that opens with the server's start line;
the board wakes no session for any of them."""

from lem.board.duties import merge_wakes
from lem.model.landing import begin, taker
from lem.model.owner import due
from unit.landing.front_line import (
    EXPORT,
    at,
    authorized,
    checked,
    front_look,
    in_round,
    rebased,
    waiting,
)


def test_the_server_takes_the_fronts_run_and_no_session_wakes() -> None:
    """`export-notes`, approved at 10:00, holds the front after the base moved from `a1` to
    `b2`: its `start`, the `base` of the round the server's start line opens at 10:30, and the
    proposal after its checks passed on `b2` are the server's, and its session gets no wake."""
    record = authorized(waiting(EXPORT, at(10)))
    begun = in_round(record, at(10, 30), line=begin.FRONT)
    proposing = checked(rebased(begun, at(10, 31)), at(10, 35))
    looks = [front_look(one) for one in (record, begun, proposing)]
    assert [due.actor_of(look) for look in looks] == [taker.SERVER] * 3
    assert merge_wakes.own_step(record, looks[0].basis) is None
