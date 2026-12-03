"""The owner's careful decision applies to the proposal and to new merge calls."""

from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.app.landing import pr_text
from lem.model.decisions import log
from lem.model.landing import (
    careful,
    careful_words,
    green,
    merge,
    merge_approval,
    merge_texts,
    propose,
    propose_careful,
    review,
    review_due,
    review_said,
)
from lem.records.landing.propose import Proposed, Standing
from lem.records.landing.record import Landing
from lem.records.landing.review import Counts, Reviewed
from lem.records.landing.start import Resolution
from lem.records.work import Plan
from unit.landing.merges import BY_MERGER, code_of, facing, opened
from unit.landing.proposals import FACTS, full, small, with_landing
from unit.landing.worlds import (
    BASE,
    MOMENT,
    OTHER,
    PROPOSED,
    PULL,
    READ,
    REVIEWED,
    RULES,
    STARTED,
    TIP,
    TREE,
    world,
)

if TYPE_CHECKING:
    from lem.records.record import Record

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
            lowered=(),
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
        reasons_digest=merge_texts.digest_of((), PROPOSED.contract),
        by_act="board",
        at=MOMENT,
    )
    record = opened(standing=standing, reviews=(replace(REVIEWED, kind="full"),))
    assert merge_approval.stands(record).standing == standing
    changed = log.logged(record, asked=CAREFUL, now=MOMENT)
    assert merge_approval.stands(changed).standing is None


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


ROUND_SAID = replace(
    REVIEWED,
    tip=OTHER,
    kind="full",
    careful=True,
    careful_why="it charges a card.",
    findings=(),
    counts=Counts(),
    to_file=(),
)
RESOLUTION_SAID = replace(
    REVIEWED,
    attempt=2,
    tip=TIP,
    of="resolution",
    scope="resolution",
    kind="full",
    careful=False,
    careful_why="the resolution reaches no topic",
    findings=(),
    counts=Counts(),
    to_file=(),
)


def resolved(**landing: object) -> Record:
    """A task on the standard track whose round called it careful, then met a conflict with
    the base that a builder resolved, and whose one read of the resolution says not careful."""
    made = with_landing(
        full(),
        started=replace(STARTED, conflicting=True),
        resolution=Resolution(
            files=("shop.txt",), before=OTHER, after=TIP, base=BASE, read=2
        ),
        reviews=(ROUND_SAID, RESOLUTION_SAID),
        filed=(),
    )
    return with_landing(made, **landing)


def test_a_round_s_careful_call_stands_at_propose_after_a_resolution_read_says_no() -> (
    None
):
    record = resolved()
    rules = replace(RULES, careful="owner")
    facts = replace(FACTS, notes=f"{FACTS.notes}\n## Migration\n\nnone\n")
    proposal = propose.decide(record, world(rules=rules), facts, "feat: the word")
    assert isinstance(proposal, propose.Proposal), proposal
    assert proposal.careful == ("the review says so: it charges a card",)
    assert careful.reasons(record, careful.Edits()) == (
        "the review says so: it charges a card.",
    )
    made = proposal.proposed
    assert (made.green, made.careful, made.who_acts) == (True, True, "owner")
    opened_now = with_landing(
        replace(record, task=replace(record.task, status="open")),
        phase="open",
        pushed=TIP,
        proposed=made,
        pull=PULL,
        reads=(READ,),
    )
    found = merge.authority(opened_now, facing(rules=rules))
    assert found == merge.CAREFUL


def test_a_proposal_saved_as_not_careful_before_the_update_is_still_the_owner_s() -> (
    None
):
    saved = replace(PROPOSED, careful=False, who_acts="merger")
    record = opened(reviews=(ROUND_SAID, RESOLUTION_SAID), proposed=saved)
    rules = replace(RULES, careful="owner")
    assert merge.authority(record, facing(rules=rules)) == merge.CAREFUL


def test_the_reasons_of_a_proposal_keep_the_words_of_the_release_before() -> None:
    """The fast track's standing approval keeps a digest of the reasons' words
    (`merge_texts.digest_of`): a proposal made again on a clean rebase across the update
    keeps his approval only with the same words."""
    plan = Plan(path="docs/plans/p.md", careful="money moves")
    planned = with_landing(small(plan=plan), reviews=(ROUND_SAID,))
    assert propose_careful.why(planned, FACTS) == (
        "the plan says so",
        "the review says so: it charges a card",
    )
    both = replace(RESOLUTION_SAID, careful=True, careful_why="the resolution charges.")
    twice = with_landing(small(), reviews=(ROUND_SAID, both))
    assert propose_careful.why(twice, FACTS) == (
        "the review says so: the resolution charges",
    )
    reasons = green.reasons(twice, propose_careful.why(twice, FACTS), world())
    assert reasons[0].startswith(
        "careful on the fast track (the review says so: the resolution charges)"
    )
