"""One task at the front, and the server takes one run at a time (criterion 9 of
`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, tasks 1 and 2): while the
server runs `export-notes` on the moved base, `gift-note`, which the merge agent cleared later,
waits behind it with no rebase, no checks and no read of its own; and when a merge outside Lem's
line moves the base again during that run, the second clean rebase of `export-notes` and its
checks there are still the server's."""

from lem.model.landing import begin, merge_front, phases, taker
from lem.model.owner import due
from unit.landing.front_line import (
    EXPORT,
    GIFT,
    REBASED,
    at,
    authorized,
    cleared,
    front_look,
    in_round,
    rebased,
    waiting,
)
from unit.landing.merges import moved

# `t3`, the tip of `export-notes` rebased once more onto the base a merge on GitHub moved.
AGAIN = "d" * 40
THIRD, THIRD_TREE = "7" * 40, "4" * 40


def test_a_task_cleared_after_the_front_waits_for_its_run() -> None:
    """`gift-note`, cleared by the merge agent at 10:05, behind `export-notes` at the front: its
    step is the wait that names `export-notes`."""
    found = phases.due(cleared(GIFT, at(10, 5)), moved(front=EXPORT))
    assert (found.step, EXPORT in found.why) == ("wait", True), found


def test_a_second_clean_rebase_in_the_fronts_run_stays_the_servers() -> None:
    """`export-notes`, approved at 10:00, in the round the server began at 10:30, rebased into
    `t2` on `b2`, then into `t3` on `c3` when a merge on GitHub moved the base: its checks on
    `c3` are the server's, and the task still holds the front."""
    begun = in_round(authorized(waiting(EXPORT, at(10))), at(10, 30), line=begin.FRONT)
    first = rebased(begun, at(10, 31))
    second = rebased(first, at(10, 40), tip=AGAIN, base=THIRD)
    landing = second.landing
    assert landing is not None
    assert landing.based is not None
    assert landing.based.before == REBASED
    look = front_look(second, base=THIRD, tree=THIRD_TREE)
    assert due.actor_of(look) == taker.SERVER
    line = (second, cleared(GIFT, at(10, 5)))
    assert merge_front.front(line, land="agent") == EXPORT
