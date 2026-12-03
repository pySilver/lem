"""A base that moved under a passed run (`model/landing/base.py`, `checks.py`, `moved_base.py`):
the run counts with no conflict, and the branch goes onto the newest base only before a run that
comes anyway, on a conflict, or in a round that counts a run only there."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing import base, begin, checks, phases, start
from lem.model.landing.world import Due, Held
from lem.records.landing.merge import Refused
from lem.records.landing.propose import Standing
from lem.records.landing.start import Started
from unit.landing.worlds import (
    BASED,
    CHECKED,
    MOMENT,
    OPENED,
    PREPARED,
    PROPOSED,
    READ,
    SEEN,
    TIP,
    TREE,
    task,
    world,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.model.landing.world import World
    from lem.records.record import Record

# The commit origin's base moved to while the checks ran on `BASE`, and its tree.
MOVED = "4" * 40
MOVED_TREE = "5" * 40
# The tip a repair or a review fix made after the run.
FIXED = "2" * 40
OFF = "the branch is not on origin's base as it is now"
# origin's base at `MOVED`, which the tip does not hold.
MOVED_ON = world(base=MOVED, base_tree=MOVED_TREE, base_in_tip=False)
APPROVAL = Standing(tip=TIP, reasons_digest="d", by_act="board", at=MOMENT)
ROUND = replace(READ, base=MOVED, base_tree=MOVED_TREE, base_call="another round")
# The steps a case of a whole round takes, more than one round of them.
STEPS = 12


def started(record: Record, seen: World) -> Record:
    """The record after `start` began the new round of an open task."""
    made = start.decide(record, seen, start.Facts(), conflicting=False)
    assert isinstance(made, Started), made
    return begin.begun(record, made)


def put_on(record: Record, seen: World) -> Record:
    """The record after `base` put the tip, which holds origin's base, on it."""
    assert base.decide(record, seen, base.Facts(ahead=1), "/w") == "onto"
    after = base.After(tip=TIP, tree=TREE, ahead=1)
    return landed(record, based=base.judged(seen, after))


def ran(record: Record, seen: World) -> Record:
    """The record after a passed run of the checks on the tip and origin's base now."""
    run = replace(CHECKED, base=seen.base, base_tree=seen.base_tree)
    return landed(record, checked=run)


def proposed(record: Record, seen: World) -> Record:
    """The record after `propose` proposed the tip again on origin's base now: open, the
    reads kept."""
    made = replace(PROPOSED, base=seen.base)
    return replace(landed(record, phase="open", proposed=made), task=record.task)


def landed(record: Record, **fields: object) -> Record:
    """The record with `fields` over its landing."""
    assert record.landing is not None
    return replace(record, landing=replace(record.landing, **fields))


ROUND_STEPS: dict[str, Callable[[Record, World], Record]] = {
    "start": started,
    "base": put_on,
    "checks": ran,
    "propose": proposed,
}


def test_a_passed_run_on_a_base_that_moved_with_no_conflict_goes_on_to_the_proposal() -> (
    None
):
    record = task(**PREPARED)
    assert base.holds(record, MOVED_ON) == Held(why=base.STAYS)
    assert checks.holds(record, MOVED_ON) == Held(why="the checks passed on this tip")
    unread = task(**{**PREPARED, "reviews": (), "filed": ()})
    assert phases.due(unread, MOVED_ON).step == "read"
    assert phases.due(task(**{**PREPARED, "filed": ()}), MOVED_ON).step == "file"
    assert phases.due(record, MOVED_ON).step == "propose"


def test_a_first_run_a_repair_and_a_review_fix_each_go_onto_the_newest_base_first() -> (
    None
):
    first = task(**{**PREPARED, "checked": None})
    red = task(**{**PREPARED, "checked": replace(CHECKED, outcome="red")})
    reviewed = task(**PREPARED)
    fixed = replace(MOVED_ON, tip=FIXED)
    why = f"{OFF}: no passed run of the checks covers the tip, so the next run is on it"
    for record, seen in ((first, MOVED_ON), (red, fixed), (reviewed, fixed)):
        assert base.holds(record, seen) == Due(step="base", why=why)
        assert phases.due(record, seen).step == "base"


def test_a_conflict_with_the_newest_base_takes_the_rebase_and_a_run_on_it() -> None:
    record = task(**PREPARED)
    clash = replace(MOVED_ON, base_conflict=True)
    assert base.holds(record, clash) == Due(
        step="base", why=f"{OFF}: git's merge of the tip onto it has a conflict"
    )
    rebased = task(
        **{**PREPARED, "based": replace(BASED, tip=FIXED, base=MOVED, before=TIP)}
    )
    after = replace(MOVED_ON, tip=FIXED, base_in_tip=True)
    assert isinstance(base.holds(rebased, after), Held)
    assert phases.due(rebased, after).step == "checks"


def test_another_round_of_the_merge_agent_runs_on_the_newest_base() -> None:
    asked = {**PREPARED, "proposed": PROPOSED, "reads": (ROUND,)}
    record = task(**asked)
    why = f"{OFF}: the merge agent's read asked another round on origin's base as it is now"
    assert base.holds(record, MOVED_ON) == Due(step="base", why=why)
    holding = replace(MOVED_ON, base_in_tip=True)
    assert base.holds(record, holding) == Due(step="base", why=why)
    onto = {**asked, "based": replace(BASED, base=MOVED)}
    assert isinstance(base.holds(task(**onto), holding), Held)
    assert phases.due(task(**onto), holding).step == "checks"
    ran = task(**{**onto, "checked": replace(CHECKED, base=MOVED)})
    assert phases.due(ran, holding).step == "propose"


def test_an_approval_that_stands_counts_a_run_only_on_the_newest_base_until_a_red_recheck() -> (
    None
):
    record = task(**{**PREPARED, "standing": APPROVAL})
    why = f"{OFF}: the owner's approval stands, and its run is on origin's base as it is now"
    assert base.holds(record, MOVED_ON) == Due(step="base", why=why)
    red = Refused(tip=TIP, source="lem", kind="rule", by="owner", line="red", at=MOMENT)
    repairing = task(**{**PREPARED, "standing": APPROVAL, "refused": red})
    assert base.holds(repairing, MOVED_ON) == Held(why=base.STAYS)
    assert phases.due(repairing, MOVED_ON).step == "propose"


def test_another_round_on_a_tip_that_holds_the_new_base_is_named_once() -> None:
    # The tip holds origin's base at `MOVED`, its checks ran on `BASE`, and the merge
    # agent's read of the tip on `MOVED` says another round.
    holding = replace(MOVED_ON, base_in_tip=True, pull=SEEN, remote=TIP)
    record = task("open", **{**OPENED, "reads": (READ, ROUND)})
    named: list[str] = []
    for _ in range(STEPS):
        due = phases.due(record, holding)
        named.append(due.step)
        if due.step not in ROUND_STEPS:
            break
        record = ROUND_STEPS[due.step](record, holding)
    assert named.count("start") == 1, named
