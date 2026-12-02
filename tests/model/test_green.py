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
    green_words,
    merge,
    merge_careful,
    merge_texts,
    propose,
    review,
)
from lem.model.landing.propose_facts import small
from lem.records.decisions import CriterionChanged, Decision, Taken
from lem.records.landing.checks import Lowered
from lem.records.landing.record import Landing
from model.landings import LANDING, any_records, any_worlds
from unit.landing.proposals import changed, picked, taken
from unit.landing.worlds import PREPARED, task, world

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.decisions import Level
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
    held = merge_careful.holds(
        marked=bool(careful),
        owner_said=record.task.owner_careful is not None,
        setting=world.rules.careful,
    )
    if made.who_acts == "merger":
        assert made.green
        assert not held
        assert world.rules.land == "agent"
    else:
        assert held or made.reasons or world.rules.land == "owner"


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
    if merge_careful.careful(record):
        assert reason == merge.CAREFUL
    else:
        assert (reason == merge.NOT_GREEN) == (proposed is None or bool(now))


def test_a_criterion_changed_with_no_decision_behind_it_is_a_reason_in_its_own_words() -> (
    None
):
    change = changed(2, "changed", 1, "the login takes a code.")
    record = replace(PLAIN_RECORD, task=replace(PLAIN_RECORD.task, decisions=(change,)))
    assert "criterion 1 changed during the build: the login takes a code." in (
        green.reasons(record, ())
    )


@LANDING
@given(
    by=st.sampled_from(("owner", "lead", "dialectic")),
    on_breaker=st.booleans(),
)
def test_a_change_the_owner_s_help_on_a_breaker_made_is_his_and_no_reason(
    by: Level, *, on_breaker: bool
) -> None:
    decision = taken(
        3, "where the code goes", "a field", by, breaker=1 if on_breaker else None
    )
    change = changed(4, "changed", 1, "the login takes a code.", decision=3)
    made = replace(
        PLAIN_RECORD, task=replace(PLAIN_RECORD.task, decisions=(decision, change))
    )
    his = by == "owner" and on_breaker
    why = green_words.change_why(made, change)
    assert ("the owner's help on breaker 1" in why) == his
    assert why.endswith('took "a field"')
    assert (not green.changed(made)) == his


# Decisions and lowered bars that give a reason, each with words to change: a pick of the
# dialectic, a pick no level settled, a criterion changed during the build, and the bar of the
# guides lowered with the review's word on it or none.
DECISIONS = (
    picked(1, "Where the word goes", "the first line"),
    taken(2, "Which word", "the short one", "lead", unsettled=True),
    changed(3, "changed", 1, "the login takes a code."),
)
LOWERED = (
    Lowered(
        path="tests/unit/guides/test_guides.py",
        how="1 assertion(s) fewer",
        reason="the case is removed on the owner's word.",
        reviewer="the reason holds: the owner's word says the 800 is no hard limit",
    ),
    Lowered(path="tests/unit/test_login.py", how="a test removed"),
)
OTHER_WORDS = "in other words"
# The kinds whose words `reworded` changes. The careful topic of the fast track's line is a
# fact of that line (which topic), not its wording: it is not reworded here.
REWORDED = frozenset(("decision", "criterion-changed", "lowered"))


def reworded_decision(decision: Decision) -> Decision:
    """`decision` with other words for what was asked, what was chosen and why."""
    if isinstance(decision, Taken):
        return replace(decision, what=OTHER_WORDS, chose=OTHER_WORDS, why=OTHER_WORDS)
    if isinstance(decision, CriterionChanged):
        return replace(decision, why=f"{OTHER_WORDS}.")
    return decision


def reworded(record: Record) -> Record:
    """`record` with other words in every reason it gives: each decision's, each lowered
    bar's reason and the review's word on it."""
    decisions = tuple(map(reworded_decision, record.task.decisions))
    made = replace(record, task=replace(record.task, decisions=decisions))
    landing = made.landing
    checked = landing.checked if landing else None
    if landing is None or checked is None:
        return made
    lowered = tuple(
        replace(one, reason=OTHER_WORDS, reviewer=OTHER_WORDS if one.reviewer else None)
        for one in checked.lowered
    )
    return replace(
        made, landing=replace(landing, checked=replace(checked, lowered=lowered))
    )


@LANDING
@given(
    any_records(),
    any_worlds() | st.none(),
    CAREFUL,
    st.lists(st.sampled_from(DECISIONS), unique=True, min_size=1, max_size=3),
    st.lists(st.sampled_from(LOWERED), unique=True, max_size=2),
)
def test_a_changed_wording_of_any_reason_changes_no_key(
    record: Record,
    world: World | None,
    careful: tuple[str, ...],
    decisions: list[Taken | CriterionChanged],
    lowered: list[Lowered],
) -> None:
    task_now = replace(record.task, decisions=(*record.task.decisions, *decisions))
    made = replace(record, task=task_now)
    landing = made.landing
    if landing is not None and landing.checked is not None:
        checked = replace(landing.checked, lowered=tuple(lowered))
        made = replace(made, landing=replace(landing, checked=checked))
    found = green.found(made, careful, world)
    again = green.found(reworded(made), careful, world)
    assert [reason.key for reason in again] == [reason.key for reason in found]
    words = tuple(reason.text for reason in found if reason.text is not None)
    assert words == green.reasons(made, careful, world)
    # each reason whose words the case changed: other words, the same key; a drawn decision
    # always gives one
    chosen = [
        (before, after)
        for before, after in zip(found, again, strict=True)
        if before.key.kind in REWORDED
    ]
    assert chosen
    for before, after in chosen:
        assert after.text != before.text
        assert after.key == before.key
