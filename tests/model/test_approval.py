"""The one rule of the owner's approval of a merge (`merge_approval.stands`) over drawn records:
his approval of a proposal made with the look of now stands for that proposal; a changed wording
of any reason never changes whether it stands; a new reason, other criteria, or a reason the
record cannot prove holds it; and the merge duty, the line of approved tasks and the owner's
merge wait follow the rule for the same record."""

from typing import TYPE_CHECKING

from hypothesis import given
from hypothesis import strategies as st
from msgspec.structs import replace

from lem.app.owner import forge
from lem.board.duties import merge as merge_duty
from lem.model.landing import merge_approval, merge_front, propose
from lem.model.owner import due, merging
from lem.model.owner.looks import Look, MergeBasis
from lem.records.landing.checks import Lowered
from lem.records.landing.record import Landing
from model.landings import LANDING, any_records, any_worlds, opened_landings
from model.test_green import reworded
from unit.landing.proposals import picked
from unit.landing.worlds import CHECKED, MOMENT

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.record import Record

# A decision of his taken without him that no drawn record holds.
NEW = picked(9, "Which file", "the short one")
NOQA = Lowered(path="calc.py", how="noqa", line="import os  # noqa: F401")


def approved(record: Record, world: World) -> Record:
    """`record` with a proposal made with the look `world`, and his approval of it."""
    landing = record.landing or Landing()
    made = propose.made(record, world, ())
    granted = merge_approval.granted(made, "board", MOMENT)
    return replace(
        record, landing=replace(landing, proposed=made, standing=granted, refused=None)
    )


@LANDING
@given(any_records(), any_worlds(), st.sampled_from((None, "look")))
def test_his_approval_of_the_proposal_on_record_stands_for_it(
    record: Record, world: World, look: str | None
) -> None:
    found = approved(record, world)
    landing = found.landing
    assert landing is not None and landing.proposed is not None
    keys = landing.proposed.reason_keys or ()
    if any(key.unproven for key in keys):
        return
    answer = merge_approval.stands(found, world if look else None)
    assert answer.why is None, answer.why


@LANDING
@given(any_records(), any_worlds(), st.sampled_from((None, "look")))
def test_a_changed_wording_of_any_reason_never_changes_whether_it_stands(
    record: Record, world: World, look: str | None
) -> None:
    found = approved(record, world)
    seen = world if look else None
    before = merge_approval.stands(found, seen)
    after = merge_approval.stands(reworded(found), seen)
    assert after.why == before.why


@LANDING
@given(any_records(), any_worlds())
def test_a_new_reason_holds_it_and_its_going_lets_it_stand_again(
    record: Record, world: World
) -> None:
    found = approved(record, world)
    before = merge_approval.stands(found)
    task = found.task
    held = replace(found, task=replace(task, decisions=(*task.decisions, NEW)))
    answer = merge_approval.stands(held)
    assert answer.standing is None
    assert answer.approval == before.approval
    assert merge_approval.stands(found).why == before.why


@LANDING
@given(any_records(), any_worlds())
def test_other_criteria_hold_it_with_the_same_reasons(
    record: Record, world: World
) -> None:
    found = approved(record, world)
    criteria = found.task.criteria
    if not criteria.approvals or not criteria.approvals[-1].criteria:
        return
    last = criteria.approvals[-1]
    first = replace(last.criteria[0], text=f"{last.criteria[0].text} Or not.")
    other = replace(last, criteria=(first, *last.criteria[1:]))
    changed = replace(criteria, approvals=(*criteria.approvals[:-1], other))
    moved = replace(found, task=replace(found.task, criteria=changed))
    assert merge_approval.stands(moved).standing is None


@LANDING
@given(any_records(), any_worlds())
def test_a_reason_the_record_cannot_prove_holds_it(
    record: Record, world: World
) -> None:
    landing = record.landing
    if landing is None:
        return
    checked = replace(landing.checked or CHECKED, lowered=(NOQA, NOQA))
    found = approved(replace(record, landing=replace(landing, checked=checked)), world)
    answer = merge_approval.stands(found)
    assert answer.standing is None
    assert answer.approval is not None


@LANDING
@given(opened_landings())
def test_the_merge_duty_the_line_and_the_owners_wait_follow_the_rule(
    record: Record,
) -> None:
    standing = merge_approval.stands(record).standing
    if merge_front.waits(record):
        assert standing is not None
    look = Look(record=record, basis=MergeBasis())
    wait = merging.merge_wait(look)
    landing = record.landing or Landing()
    if wait == merging.MERGES and landing.accepted is None:
        assert due.opened(look).standing == (standing is not None)
    by = merge_duty.merger_of(record, forge.Look(), frozenset())
    if by is not None:
        assert (by == "owner") == (standing is not None)
