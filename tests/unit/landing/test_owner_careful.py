"""The owner's careful decision applies to the proposal and to new merge calls."""

import msgspec
from msgspec.structs import replace

from lem.app.landing import pr_text
from lem.model.decisions import log
from lem.model.landing import (
    careful,
    careful_words,
    merge,
    merge_standing,
    propose,
    propose_careful,
    review,
    review_due,
    review_said,
)
from lem.records.landing.propose import Proposed, Standing
from lem.records.landing.record import Landing
from lem.records.landing.review import Reviewed
from unit.landing.merges import BY_MERGER, code_of, facing, opened
from unit.landing.proposals import FACTS, full, small, with_landing
from unit.landing.worlds import (
    MOMENT,
    PROPOSED,
    REVIEWED,
    RULES,
    TIP,
    TREE,
    world,
)

OWNER_SAYS = "the owner says so"
CAREFUL = log.Logged(
    by="owner",
    what="whether the task is careful",
    chose="careful until its merge",
    why="it reaches the invoice",
)


def test_an_owner_careful_decision_survives_the_reviewers_negative_call() -> None:
    record = log.logged(with_landing(small(), reviews=()), asked=CAREFUL, now=MOMENT)
    assert record.task.owner_careful == MOMENT
    independent = review.decide(
        record,
        world(),
        review_said.Said(
            attempt=1,
            tip=TIP,
            kind="full",
            answered=("claude",),
            careful=False,
            careful_why="the change reaches no configured topic",
            ran=(review_said.Named(name="full set", why=OWNER_SAYS),),
        ),
        review_due.Facts(careful=careful.reasons(record, careful.Edits())),
    )
    assert isinstance(independent, Reviewed)
    record = with_landing(record, reviews=(independent,))
    facts = replace(FACTS, notes=f"{FACTS.notes}\n## Migration\n\nnone\n")
    proposal = propose.decide(record, world(), facts, "Fix the login")
    assert isinstance(proposal, propose.Proposal)
    assert proposal.careful == (OWNER_SAYS,)
    assert proposal.proposed.careful and proposal.proposed.who_acts == "owner"
    assert not proposal.proposed.green
    assert f"careful: yes, {OWNER_SAYS}" in pr_text.body(record, proposal, facts)


def test_the_locked_call_honors_an_owner_careful_decision_after_proposal() -> None:
    record = opened(reviews=(replace(REVIEWED, kind="full"),))
    changed = log.logged(record, asked=CAREFUL, now=MOMENT)
    assert code_of(merge.decide(changed, facing(), BY_MERGER, TREE)) == "careful-review"


def test_the_proposal_keeps_the_old_fields_beside_the_owners_careful_word() -> None:
    old = msgspec.json.encode(replace(PROPOSED, careful=True, who_acts="owner"))
    previous = msgspec.json.decode(old, type=Proposed)
    assert previous.careful and not previous.owner_careful
    written = msgspec.json.encode(replace(previous, owner_careful=True))
    assert msgspec.json.decode(written) == {
        **msgspec.json.decode(old),
        "owner_careful": True,
    }


def test_a_late_careful_decision_changes_the_reasons_of_a_fast_track_standing_merge() -> (
    None
):
    standing = Standing(
        tip=TIP,
        reasons_digest=merge_standing.digest_of((), PROPOSED.contract),
        by_act="board",
        at=MOMENT,
    )
    record = opened(standing=standing, reviews=(replace(REVIEWED, kind="full"),))
    assert merge_standing.standing_of(record) == standing
    changed = log.logged(record, asked=CAREFUL, now=MOMENT)
    assert merge_standing.standing_of(changed) is None


def test_an_agent_decision_does_not_set_the_owners_careful_word() -> None:
    agent = replace(CAREFUL, by="lem")
    record = log.logged(small(), asked=agent, now=MOMENT)
    assert record.task.owner_careful is None
    assert careful.reasons(record, careful.Edits()) == ()


def test_the_latest_call_stands_when_the_record_has_only_resolution_reads() -> None:
    old = replace(REVIEWED, of="resolution", careful=True, careful_why="charges a card")
    past = replace(old, attempt=2, careful_why="changes the account")
    kept = Landing(reviews=(old, past))
    assert careful_words.review_reason(kept) == (
        "the review says so: changes the account",
    )
    no = replace(past, careful=False)
    assert careful_words.review_reason(replace(kept, reviews=(old, no))) == ()


def test_a_round_s_careful_call_stands_at_propose_after_a_resolution_read_says_no() -> (
    None
):
    round_said = replace(
        REVIEWED, kind="full", careful=True, careful_why="it charges a card."
    )
    resolution_said = replace(
        REVIEWED,
        attempt=2,
        of="resolution",
        careful=False,
        careful_why="the resolution reaches no topic",
    )
    record = with_landing(full(), reviews=(round_said, resolution_said))
    called = propose_careful.why(record, FACTS)
    assert called == careful.reasons(record, careful.Edits())
    assert called == ("the review says so: it charges a card",)
    made = propose.made(record, world(rules=replace(RULES, careful="owner")), called)
    assert (made.green, made.careful, made.who_acts) == (True, True, "owner")
