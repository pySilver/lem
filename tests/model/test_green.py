"""Green over drawn records (`model/landing/green.py`, `propose.made`; `landing.md` H 5): one
function, whose reasons are empty exactly when the proposal says green; who merges follows from
them; the reasons the checks, the review, a careful fast task and the owner's approval give are
there whenever their cause is; and a reason's key does not change with its words."""

from typing import TYPE_CHECKING

from hypothesis import given
from hypothesis import strategies as st
from msgspec.structs import replace

from lem.model.landing import (
    green,
    merge,
    merge_texts,
    propose,
    review,
)
from lem.model.landing.propose_facts import small
from lem.records.decisions import CriterionChanged, Decision, Taken
from lem.records.landing.record import Landing
from model.landings import LANDING, any_records, any_worlds
from unit.landing.proposals import changed
from unit.landing.worlds import PREPARED, task, world

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.landing.review import Reviewed
    from lem.records.record import Record

PLAIN = world()
PLAIN_RECORD = task(**PREPARED)
CAREFUL = st.sampled_from(((), ("the login",), ("the login", "the plan says so")))


@LANDING
@given(any_records(), any_worlds(), CAREFUL)
def test_a_proposal_is_green_exactly_when_green_gives_no_reason(
    record: Record, world: World, careful: tuple[str, ...]
) -> None:
    made = propose.made(record, world, careful)
    assert made.reasons == green.reasons(record, careful, world)
    assert made.green == (not made.reasons)
    assert made.careful == bool(careful)
    # A careful request is no input of who merges: only these are.
    his = (
        bool(made.reasons)
        or world.rules.land == "owner"
        or record.task.owner_review is not None
        or world.feature is not None
    )
    assert (made.who_acts == "owner") == his


@LANDING
@given(any_records(), CAREFUL)
def test_each_cause_of_not_green_gives_its_reason(
    record: Record, careful: tuple[str, ...]
) -> None:
    landing = record.landing or Landing()
    reasons = green.reasons(record, careful)
    checked = landing.checked
    if checked is None or checked.outcome != "passed":
        assert "the checks did not pass" in reasons
    last = review.newest(landing)
    if last is not None and review.must_fix(last):
        assert any("must-fix" in reason for reason in reasons)
    if careful and small(record):
        assert reasons[0].startswith("careful on the fast track")
    approvals = record.task.criteria.approvals
    if approvals and approvals[-1].by == "alone":
        assert any("did not approve the criteria" in reason for reason in reasons)


@LANDING
@given(any_records())
def test_the_merge_reads_again_green_s_own_reasons_and_the_proposal_s_fast_lines(
    record: Record,
) -> None:
    now = merge_texts.reasons_now(record, PLAIN)
    plain = green.reasons(record, (), PLAIN)
    assert now[len(now) - len(plain) :] == plain
    fast = now[: len(now) - len(plain)]
    assert all(reason.startswith("careful on the fast track") for reason in fast)
    proposed = (record.landing or Landing()).proposed
    reason = merge.authority(record, PLAIN)
    if record.task.owner_review is None:
        assert (reason == merge.NOT_GREEN) == (proposed is None or bool(now))


def test_a_criterion_changed_with_no_decision_behind_it_is_a_reason_in_its_own_words() -> (
    None
):
    change = changed(2, "changed", 1, "the login takes a code.")
    record = replace(PLAIN_RECORD, task=replace(PLAIN_RECORD.task, decisions=(change,)))
    assert "criterion 1 changed during the build: the login takes a code." in (
        green.reasons(record, ())
    )


OTHER_WORDS = "in other words"


def reworded_decision(decision: Decision) -> Decision:
    """`decision` with other words for what was asked, what was chosen and why."""
    if isinstance(decision, Taken):
        return replace(decision, what=OTHER_WORDS, chose=OTHER_WORDS, why=OTHER_WORDS)
    if isinstance(decision, CriterionChanged):
        return replace(decision, why=f"{OTHER_WORDS}.")
    return decision


def reworded_review(review: Reviewed) -> Reviewed:
    """`review` with other words for each lowered bar's reason and its sentence on it."""
    lowered = tuple(
        replace(one, reason=OTHER_WORDS if one.reason else None, why=OTHER_WORDS)
        for one in review.lowered
    )
    return replace(review, lowered=lowered)


def reworded(record: Record) -> Record:
    """`record` with other words in every reason it gives: each decision's, each lowered
    bar's reason and the review's word on it."""
    decisions = tuple(map(reworded_decision, record.task.decisions))
    made = replace(record, task=replace(record.task, decisions=decisions))
    landing = made.landing
    if landing is None:
        return made
    reviews = tuple(map(reworded_review, landing.reviews))
    return replace(made, landing=replace(landing, reviews=reviews))
