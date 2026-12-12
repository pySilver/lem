"""The one rule of the owner's approval of a merge (`merge_approval.stands`) over drawn records:
his approval of a proposal made with the look of now stands for that proposal; a changed wording
of any reason never changes whether it stands; a new reason or other criteria hold it, and so
does each change of a fact that changes the words main's digest compared; an approval with no
keys stands as main's rule says; the merge duty, the line of approved tasks and the owner's
merge wait follow the rule for the same record; and with his word that he reviews the task, no
reader gives its merge to the merge agent, and an approval that did not see that word does
not stand."""

from datetime import timedelta
from typing import TYPE_CHECKING

from hypothesis import given
from hypothesis import strategies as st
from msgspec.structs import replace

from lem.app.owner import forge
from lem.board.duties import merge as merge_duty
from lem.model.criteria import contract
from lem.model.landing import (
    careful_words,
    green,
    green_reason,
    merge,
    merge_approval,
    merge_front,
    merge_texts,
    propose,
)
from lem.model.owner import due, merging
from lem.model.owner.looks import Look, MergeBasis
from lem.records.landing.checks import Outcome
from lem.records.landing.record import Landing
from lem.records.landing.review import Counts, Named
from model.landings import LANDING, WORD, any_records, any_worlds, opened_landings
from model.test_green import reworded
from unit.landing.proposals import picked
from unit.landing.worlds import CHECKED, MOMENT, REVIEWED

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.model.landing.world import World
    from lem.records.landing.propose import Standing
    from lem.records.record import Record

# A decision of his taken without him that no drawn record holds.
NEW = picked(9, "Which file", "the short one")
# A lowered bar the review found and did not hold.
SKIP = Named(
    name="calc.py",
    line=1,
    what="a comment that tells the linter to skip an unused import",
    holds=False,
    why="the import is used nowhere",
)
LATER = MOMENT + timedelta(days=1)
# The first words of the why where the rule holds an approval that main's rule let stand:
# a refusal of the proposed tip on record, which the line read by itself on main.
HELD = "the merge of "


def approved(record: Record, world: World) -> Record:
    """`record` with a proposal made with the look `world`, and his approval of it."""
    landing = record.landing or Landing()
    made = propose.made(record, world, ())
    granted = merge_approval.granted(made, ("board", WORD), MOMENT, review_seen=None)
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


def bar_lower(record: Record) -> Record:
    """One more lowered bar in the newest answered review's list, or the first one another:
    what it is is a fact. A record with no answered review has no list, and stays."""
    landing = record.landing or Landing()
    answered = [at for at, one in enumerate(landing.reviews) if one.answered]
    if not answered:
        return record
    at = answered[-1]
    bars = landing.reviews[at].lowered
    first = replace(bars[0], what=f"{bars[0].what}, and 1 more") if bars else SKIP
    review = replace(landing.reviews[at], lowered=(first, *bars[1:]))
    reviews = (*landing.reviews[:at], review, *landing.reviews[at + 1 :])
    return replace(record, landing=replace(landing, reviews=reviews))


def run_red(record: Record) -> Record:
    """The run of the checks did not pass."""
    landing = record.landing or Landing()
    checked = replace(landing.checked or CHECKED, outcome="red")
    return replace(record, landing=replace(landing, checked=checked))


def commands_other(record: Record) -> Record:
    """The checks the branch brought name another command."""
    landing = record.landing or Landing()
    checked = landing.checked or CHECKED
    outcome = Outcome(
        command="make other", exit=0, last="ok", output="o.log", passed=True
    )
    brought = replace(checked, own_checks=True, outcomes=(outcome,))
    return replace(record, landing=replace(landing, checked=brought))


def later_must_fix(record: Record) -> Record:
    """A later review left two must-fix."""
    landing = record.landing or Landing()
    later = replace(REVIEWED, attempt=9, at=LATER, counts=Counts(must_fix=2))
    return replace(record, landing=replace(landing, reviews=(*landing.reviews, later)))


def silent_twice(record: Record) -> Record:
    """The review was started twice more and nobody answered."""
    landing = record.landing or Landing()
    quiet = replace(REVIEWED, answered=(), at=LATER)
    tries = (replace(quiet, attempt=8), replace(quiet, attempt=9))
    return replace(record, landing=replace(landing, reviews=(*landing.reviews, *tries)))


def mode_flipped(record: Record) -> Record:
    """The task runs alone, or with him again: how criteria approved without him came."""
    task = record.task
    mode = "with-owner" if task.mode == "alone" else "alone"
    return replace(record, task=replace(task, mode=mode))


def decided_more(record: Record) -> Record:
    """One more decision of his taken without him."""
    task = record.task
    return replace(record, task=replace(task, decisions=(*task.decisions, NEW)))


# Each change of a fact a reason's words hold, with the words' template as it is.
FACTS = st.sampled_from(
    (
        bar_lower,
        run_red,
        commands_other,
        later_must_fix,
        silent_twice,
        mode_flipped,
        decided_more,
    )
)


@LANDING
@given(any_records(), any_worlds(), FACTS)
def test_a_changed_fact_holds_his_approval_where_the_digest_of_main_ended_it(
    record: Record, world: World, change: Callable[[Record], Record]
) -> None:
    """Facts against wording: each change here is of the record's facts (a count, a command, a
    review, a run, a mode), with the code's templates as they are; the wording property above
    changes words and no fact. For an approval with keys, whenever the words of now differ from
    the ones he saw (the digest of main ends it), the rule does not let it stand: read now with
    the look, and at the next proposal of the changed record."""
    found = replace(
        approved(record, world),
        landing=replace(approved(record, world).landing or Landing(), phase="open"),
    )
    landing = found.landing
    assert landing is not None and landing.proposed is not None
    assert landing.standing is not None
    after = change(found)
    seen = merge_texts.digest_of(
        merge_texts.reasons_now(after, world), contract.mark(after.task)
    )
    if seen == landing.standing.reasons_digest:
        return
    assert merge_approval.stands(after, world).standing is None
    made = propose.made(after, world, ())
    if made.reasons != landing.proposed.reasons:
        view = merge_approval.judged(landing, made, carried=True)
        assert view is not None and view.state == "ended"


def main_standing_of(record: Record, world: World | None) -> Standing | None:
    """The rule of `main` before the one rule (`merge_standing.standing_of` at 65c30fe7f),
    copied as the oracle of an approval with no keys."""
    landing = record.landing
    if landing is None or landing.standing is None or landing.proposed is None:
        return None
    judged = landing.proposed.owner_merge
    if landing.standing.tip != landing.proposed.tip and judged is None:
        return None
    running = landing.phase == "preparing" and landing.checked is None
    reasons = landing.proposed.reasons if running else main_reasons(record, world)
    now = merge_texts.digest_of(reasons, contract.mark(record.task))
    return landing.standing if now == landing.standing.reasons_digest else None


def main_reasons(record: Record, world: World | None) -> tuple[str, ...]:
    """`merge_standing.reasons_now` at 65c30fe7f."""
    proposed = record.landing.proposed if record.landing else None
    seen = proposed.reasons if proposed else ()
    head = green.FAST.split("(", 1)[0]
    fast = green_reason.texts(green.fast(record, careful_words.owner_says(record)))
    if not fast:
        fast = tuple(reason for reason in seen if reason.startswith(head))
    return fast + green.reasons(record, (), world)


@LANDING
@given(opened_landings() | any_records(), any_worlds() | st.none())
def test_an_approval_with_no_keys_stands_as_on_main(
    record: Record, world: World | None
) -> None:
    """The rule of main holds an approval of Lem 0.4.9 and before, but where a reader
    decided by itself before and the rule decides now: a refusal of the proposed tip but Lem's
    own for a moved base. Main had no word of his that he reviews the task, so the records here
    hold none, and no approval saw one: the hold of an approval by that word is a row of the
    table (`unit/landing/test_approval_stands.py`)."""
    landing = record.landing
    if landing is None or landing.standing is None:
        return
    old = replace(landing.standing, reason_keys=None, review_seen=None)
    task = replace(record.task, owner_review=None)
    found = replace(record, task=task, landing=replace(landing, standing=old))
    answer = merge_approval.stands(found, world)
    oracle = main_standing_of(found, world)
    if answer.why is not None and answer.why.startswith(HELD):
        assert answer.standing is None
        return
    assert answer.standing == oracle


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


@LANDING
@given(opened_landings())
def test_with_his_word_that_he_reviews_it_no_reader_gives_the_merge_to_the_agent(
    record: Record,
) -> None:
    said = record.task.owner_review
    if said is None:
        return
    look = Look(record=record, basis=MergeBasis())
    assert merge.authority(record, verdict=False) == merge.REVIEWS
    assert merging.owner_reason(look) == merge.REVIEWS
    standing = merge_approval.stands(record).standing
    approval = (record.landing or Landing()).standing
    if approval is not None and said != approval.review_seen:
        assert standing is None
    if merging.merge_wait(look) == merging.MERGES:
        assert standing is not None
    by = merge_duty.merger_of(record, forge.Look(), frozenset())
    assert by in {None, "owner"}
    assert (by == "owner") == (by is not None and standing is not None)
