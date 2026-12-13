"""A repair takes the newest base one time before its next run of the checks (criterion 8 of
`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, task 4): in the round of an
approved task after the builder's fix of its red run on the moved base, `base` puts the fix on
origin's base as it is then, and after that one rebase a later move asks no second one, not for
GitHub's `BEHIND` and not for a conflict: the next rebase comes with the run of the front."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing import base
from lem.model.landing.world import Due, Held
from lem.records.landing.merge import Refused
from unit.landing.front_line import (
    EXPORT,
    REBASED,
    at,
    checked,
    in_round,
    rebased,
    waiting,
)
from unit.landing.merges import MOVED, facing
from unit.landing.worlds import CHECKED, SEEN, TREE

if TYPE_CHECKING:
    from lem.records.record import Record

# The builder's fix of `t2` on `b2` (`MOVED`), the base `c3` that moved under it meanwhile, the
# fix rebased onto `c3`, and the base `d4` that moved during the run there.
FIX = "6" * 40
THIRD, THIRD_TREE = "7" * 40, "4" * 40
ON_THIRD = "3" * 40
FOURTH, FOURTH_TREE = "8" * 40, "5" * 40


def red_on_moved() -> Record:
    """`export-notes`, approved at 10:00, in its round on `b2` begun at 10:30: rebased into
    `t2`, its checks red there at 10:40, Lem's refusal of the approved merge for it on record,
    and its builder's fix `FIX` committed on `t2`."""
    begun = rebased(in_round(waiting(EXPORT, at(10)), at(10, 30)), at(10, 31))
    landing = begun.landing
    assert landing is not None
    red = replace(CHECKED, tip=REBASED, base=MOVED, outcome="red", at=at(10, 40))
    refused = Refused(
        tip=REBASED,
        source="lem",
        kind="rule",
        by="owner",
        line="the checks are red",
        at=at(10, 40),
    )
    return replace(begun, landing=replace(landing, checked=red, refused=refused))


def test_a_repair_takes_the_newest_base_once_before_its_checks() -> None:
    """Before its checks, the fix goes onto `c3`; after its one rebase onto `c3` and a passed
    run there, the base moves to `d4`: the step `base` holds, whether GitHub shows the request
    behind its base or git's merge onto `d4` has a conflict."""
    record = red_on_moved()
    before = facing(base=THIRD, base_tree=THIRD_TREE, tip=FIX, base_in_tip=False)
    assert isinstance(base.holds(record, before), Due)
    once = checked(rebased(record, at(10, 55), tip=ON_THIRD, base=THIRD), at(11))
    behind = replace(SEEN, head=REBASED, behind=True)
    moved = {"base": FOURTH, "base_tree": FOURTH_TREE, "tip": ON_THIRD, "tree": TREE}
    later = facing(**moved, base_in_tip=False, pull=behind)
    conflicting = facing(**moved, base_in_tip=False, base_conflict=True)
    found = [base.holds(once, world) for world in (later, conflicting)]
    assert [isinstance(one, Held) for one in found] == [True, True], found


def test_a_move_between_the_repairs_rebase_and_its_checks_takes_the_branch_onto_it() -> (
    None
):
    """The fix goes onto `c3` at 10:55, and `d4` merges before its checks start: the step `base`
    is due again, so that the checks run on `d4`, the base their record names, and not on
    `c3`."""
    rebased_only = rebased(red_on_moved(), at(10, 55), tip=ON_THIRD, base=THIRD)
    moved = {"base": FOURTH, "base_tree": FOURTH_TREE, "tip": ON_THIRD, "tree": TREE}
    later = facing(**moved, base_in_tip=False)
    assert isinstance(base.holds(rebased_only, later), Due)
