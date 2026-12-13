"""A resolution of a conflict in the round of a repair is judged on the base its checks ran on
(criterion 8 of `docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, task 4;
`model/landing/repair_round.py`, `base_of`, which `resolution.tip_carries` reads): once the
repair's one look at the newest base is taken, a later move of origin's base, the merge of the
next task in the line, is the front's run's, whose own proof shows the same change."""

from lem.model.landing import repair_round
from unit.landing.front_line import at, checked, rebased
from unit.landing.merges import facing
from unit.landing.test_front_repair_base import (
    FIX,
    FOURTH,
    FOURTH_TREE,
    ON_THIRD,
    THIRD,
    THIRD_TREE,
    red_on_moved,
)


def test_a_resolution_in_the_repair_round_is_judged_on_the_base_its_checks_ran_on() -> (
    None
):
    """Before the repair's one look at the newest base, a resolution of a conflict is judged on
    origin's base now (`c3`); once its checks ran on `c3`, a move to `d4`, the merge of the next
    task in the line, leaves it judged on `c3`: the later move is the front's run's."""
    record = red_on_moved()
    now = facing(base=THIRD, base_tree=THIRD_TREE, tip=FIX, base_in_tip=False)
    assert repair_round.base_of(record, now) == THIRD
    once = checked(rebased(record, at(10, 55), tip=ON_THIRD, base=THIRD), at(11))
    later = facing(base=FOURTH, base_tree=FOURTH_TREE, tip=ON_THIRD, base_in_tip=False)
    assert repair_round.base_of(once, later) == THIRD
    assert repair_round.base_of(record, later) == FOURTH
