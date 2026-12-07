"""Carry and coverage over a rebase (`model/landing/carry.py`, `rebased.py`, `resolution.py`,
`merge_approval.py`; `landing.md` D), from the facts `base` gathered: git's merge of the reviewed
tip onto the new base against the new tree, never a record of the rebase; each carry anchored on
the tip proposed before, as `land.tip_carry` and `land.moved_carry` on `main` anchor it. The
owner's approval of the tip proposed before carries by git's merge of that tip onto the base now
too (`onto`), and the merge agent's read with it only while his approval still stands."""

from datetime import timedelta

import pytest
from msgspec.structs import replace

from lem.model.criteria import contract
from lem.model.landing import (
    base,
    carry,
    merge,
    merge_approval,
    merge_approval_keys,
    merge_texts,
    merge_why,
    proposal_carry,
    propose,
    rebased,
    resolution,
)
from lem.model.landing.rebased import Clash
from lem.records.criterion import Criterion
from lem.records.landing.merge import Refused
from lem.records.landing.propose import MergeRead, OwnerMerge, Standing
from lem.records.landing.record import Landing
from lem.records.landing.review import Counts
from lem.records.landing.start import Resolution
from unit.landing.merges import opened
from unit.landing.worlds import (
    APPROVED,
    BASE,
    BASED,
    CHECKED,
    MOMENT,
    OTHER,
    PROPOSED,
    READ,
    REVIEWED,
    TIP,
    TREE,
    world,
)

NEW = "2" * 40
MOVED = "4" * 40
LATER = MOMENT + timedelta(hours=1)
# A rebase of the reviewed and proposed tip `TIP` onto `MOVED` that git's merge showed: the
# tip `NEW`, judged an hour after the review.
CARRIED = replace(BASED, tip=NEW, base=MOVED, before=TIP, carried=True, at=LATER)
UNSHOWN = replace(CARRIED, carried=False, unshown_paths=("a.txt",))
NOW = world(tip=NEW, base=MOVED, base_tree=OTHER)
MOVED_ON = Landing(reviews=(REVIEWED,), reads=(READ,), based=CARRIED, proposed=PROPOSED)


def test_a_rebase_is_shown_only_by_a_clean_merge_with_the_tips_tree() -> None:
    assert rebased.carried(TREE, TREE)
    assert not rebased.carried(OTHER, TREE)
    assert not rebased.carried(Clash(files=("f.txt",)), TREE)
    assert not rebased.carried(None, TREE)
    assert rebased.unshown(TREE, ()) == ()
    assert rebased.unshown(OTHER, ("a.txt", "b.txt")) == ("a.txt", "b.txt")
    assert rebased.unshown(Clash(files=("f.txt",)), ("a.txt",)) == ("f.txt",)
    assert rebased.unshown(Clash(files=()), ()) == ("a path git did not name",)


def test_why_a_rebase_carried_nothing_names_its_paths_and_each_commit_left_out() -> (
    None
):
    assert rebased.why_unshown(None) is None
    assert rebased.why_unshown(CARRIED) is None
    assert rebased.why_unshown(UNSHOWN) == (
        "the rebase could not be shown to keep the change: git's merge of the tip before "
        "it onto 444444444 differs in a.txt"
    )
    left = replace(
        UNSHOWN, unshown_paths=("a.txt", "b.txt"), unshown_commits=(OTHER, TIP)
    )
    said = rebased.why_unshown(left)
    assert said is not None
    assert "differs in a.txt, b.txt;" in said
    assert said.endswith(
        "the rebase left out each commit whose patch the base holds: 999999999, 111111111, and "
        "`git cherry-pick HASH` brings one back if the base took it out again"
    )


def test_the_newest_answered_review_covers_its_tip_and_a_rebase_git_showed() -> None:
    landing = Landing(reviews=(REVIEWED,), based=CARRIED)
    assert carry.newest(landing) == REVIEWED
    assert carry.source(landing, NOW) == TIP
    assert carry.source(landing, world(tip=OTHER, base=MOVED)) is None
    assert carry.source(replace(landing, based=UNSHOWN), NOW) is None
    assert carry.source(Landing(based=CARRIED), NOW) is None


def test_a_base_that_moves_nothing_keeps_the_carry_its_merge_shows() -> None:
    # base ran again on the tip its rebase made: no rebase, the same facts
    again = replace(CARRIED, before=NEW)
    assert carry.source(Landing(reviews=(REVIEWED,), based=again), NOW) == TIP


def test_a_carry_holds_only_on_its_base_its_tip_and_for_the_review_it_judged() -> None:
    landing = Landing(reviews=(REVIEWED,), based=CARRIED)
    assert carry.source(landing, world(tip=NEW, base=BASE)) is None
    later = replace(REVIEWED, attempt=2, tip=OTHER, at=LATER + timedelta(minutes=1))
    assert carry.source(replace(landing, reviews=(REVIEWED, later)), NOW) is None


def test_a_review_in_the_same_second_as_base_is_no_source_of_a_carry() -> None:
    # a moment does not tell which came first: the review of another tip in base's second
    same = replace(REVIEWED, attempt=2, tip=OTHER, at=LATER)
    landing = Landing(reviews=(REVIEWED, same), based=CARRIED)
    assert carry.source(landing, NOW) is None


def test_base_records_the_review_it_proved_in_the_same_second() -> None:
    before = world(tip=TIP, base=MOVED, now=MOMENT)
    after = base.After(
        tip=NEW, tree=TREE, ahead=1, merged=TREE, reviewed=TREE, reviewed_tip=TIP
    )
    based = base.judged(before, after)
    assert based.reviewed == TIP
    landing = replace(MOVED_ON, based=based)
    assert carry.source(landing, NOW) == TIP
    carried_read = carry.read_carries(landing, NOW)
    assert carried_read is not None and carried_read.carried_from == TIP
    new_review = replace(REVIEWED, attempt=2, tip=OTHER)
    other = replace(landing, reviews=(*landing.reviews, new_review))
    assert carry.source(other, NOW) is None
    assert carry.read_carries(other, NOW) is None


def test_a_second_clean_rebase_keeps_the_already_carried_proposal() -> None:
    prior = replace(PROPOSED, tip=OTHER)
    based = replace(CARRIED, before=OTHER)
    landing = replace(MOVED_ON, proposed=prior, based=based)
    assert carry.proposed_carries(landing, NOW)
    unshown = replace(based, carried=False, unshown_paths=("a.txt",))
    assert not carry.proposed_carries(replace(landing, based=unshown), NOW)


def test_only_a_review_of_the_change_that_someone_answered_covers_it() -> None:
    silent = replace(REVIEWED, attempt=2, tip=OTHER, answered=())
    resolution_read = replace(REVIEWED, attempt=3, tip=OTHER, of="resolution")
    landing = Landing(reviews=(REVIEWED, silent, resolution_read))
    assert carry.newest(landing) == REVIEWED


def test_a_real_verdict_of_the_tip_proposed_before_carries_onto_a_shown_rebase() -> (
    None
):
    read = replace(
        READ,
        why="the checks covered the full change",
        by="claude/opus:high",
        brief="merge-brief-1111-2222-1.md",
    )
    moment = replace(NOW, now=LATER)
    found = carry.read_carries(replace(MOVED_ON, reads=(read,)), moment)
    assert found is not None
    assert (found.tip, found.base, found.base_tree, found.verdict) == (
        NEW,
        MOVED,
        OTHER,
        "merge",
    )
    assert (found.carried_from, found.why, found.at) == (TIP, read.why, LATER)
    assert (found.by, found.brief) == (read.by, read.brief)
    unusable = replace(READ, verdict=None, no_answer=True)
    assert carry.read_carries(replace(MOVED_ON, reads=(unusable,)), NOW) is None
    assert carry.read_carries(replace(MOVED_ON, based=UNSHOWN), NOW) is None
    assert carry.read_carries(MOVED_ON, world(tip=OTHER, base=MOVED)) is None
    assert carry.read_carries(MOVED_ON, world(tip=NEW, base=BASE)) is None
    assert carry.read_carries(replace(MOVED_ON, reads=()), NOW) is None
    assert carry.read_carries(replace(MOVED_ON, proposed=None), NOW) is None


def test_a_read_carries_only_for_the_tip_proposed_before() -> None:
    # the merge agent read OTHER; the tip proposed before and carried is TIP
    other = replace(READ, tip=OTHER)
    assert carry.read_carries(replace(MOVED_ON, reads=(other,)), NOW) is None
    elsewhere = replace(PROPOSED, tip=OTHER)
    assert carry.read_carries(replace(MOVED_ON, proposed=elsewhere), NOW) is None


def test_an_older_verdict_never_stands_in_for_a_newer_unusable_answer() -> None:
    unusable = replace(READ, verdict=None, no_answer=True, attempts=2)
    landing = replace(MOVED_ON, reads=(READ, unusable))
    assert carry.latest(landing) is None
    assert carry.read_carries(landing, NOW) is None


RESOLUTION = Resolution(files=("a.txt",), before=TIP, after=NEW, base=MOVED, read=2)
RESOLUTION_READ = replace(
    REVIEWED,
    attempt=2,
    tip=NEW,
    of="resolution",
    scope="resolution",
    findings=(),
    counts=Counts(),
    to_file=(),
)
RESOLVED = Landing(
    reviews=(REVIEWED, RESOLUTION_READ),
    reads=(READ,),
    resolution=RESOLUTION,
    proposed=PROPOSED,
)


@pytest.mark.parametrize("red", [False, True], ids=["passed", "red then passed"])
def test_a_nit_on_the_resolution_ends_approval_even_after_red_checks(
    *, red: bool
) -> None:
    digest = merge_texts.digest_of(PROPOSED.reasons, PROPOSED.contract)
    approval = Standing(tip=TIP, reasons_digest=digest, by_act="board", at=MOMENT)
    refusal = Refused(
        tip=NEW, source="lem", kind="rule", by="owner", line="red", at=MOMENT
    )
    record = opened(
        resolution=RESOLUTION,
        reviews=(REVIEWED, replace(RESOLUTION_READ, counts=Counts(nit=1))),
        standing=approval,
        refused=refusal if red else None,
    )
    proposed, _ = proposal_carry.judged(
        record, NOW, replace(PROPOSED, tip=NEW, base=MOVED)
    )
    assert proposed.owner_merge is not None and proposed.owner_merge.state == "ended"


@pytest.mark.parametrize("outside", [False, True], ids=["clean", "outside-only"])
def test_a_clean_read_of_a_resolution_carries_the_merge_read_and_the_owners_merge(
    *, outside: bool
) -> None:
    landing = RESOLVED
    if outside:
        read = replace(
            RESOLUTION_READ,
            findings=REVIEWED.findings,
            counts=REVIEWED.counts,
            to_file=REVIEWED.to_file,
        )
        landing = replace(RESOLVED, reviews=(REVIEWED, read))
    found = resolution.carries(landing, NOW, careful=False)
    assert found is not None
    assert (found.tip, found.base, found.verdict, found.carried_from) == (
        NEW,
        MOVED,
        "merge",
        TIP,
    )
    owner = OWNER
    carried = resolution.tip_carries(landing, NOW, careful=False)
    assert merge_approval.judged(
        replace(landing, standing=owner), NEXT, carried=carried
    ) == (OwnerMerge(state="stands", why="the change and its reasons stay"))
    record = replace(opened(), landing=landing)
    proposed, read = proposal_carry.judged(
        record, NOW, replace(PROPOSED, tip=NEW, base=MOVED)
    )
    assert proposed.merge_review == "carried"
    assert (
        proposed.merge_review_why
        == "The merge review carries after the read of the resolution."
    )
    assert read == found


def test_a_finding_in_the_resolution_stops_merge_review_carry() -> None:
    for counts in (Counts(must_fix=1), Counts(should=1), Counts(nit=1)):
        read = replace(RESOLUTION_READ, counts=counts)
        found = replace(RESOLVED, reviews=(REVIEWED, read))
        assert resolution.carries(found, NOW, careful=False) is None, counts
        record = replace(opened(), landing=found)
        proposed, carried = proposal_carry.judged(
            record, NOW, replace(PROPOSED, tip=NEW, base=MOVED)
        )
        assert proposed.merge_review is None, counts
        assert carried is None, counts


def test_a_resolution_carries_nothing_when_careful_read_badly_or_moved_on() -> None:
    assert resolution.carries(RESOLVED, NOW, careful=True) is None
    assert (
        resolution.carries(RESOLVED, world(tip=OTHER, base=MOVED), careful=False)
        is None
    )
    assert (
        resolution.carries(RESOLVED, world(tip=NEW, base=BASE), careful=False) is None
    )
    silent = replace(RESOLUTION_READ, answered=())
    called = replace(RESOLUTION_READ, careful=True)
    for read in (silent, called):
        found = replace(RESOLVED, reviews=(REVIEWED, read))
        assert resolution.carries(found, NOW, careful=False) is None
    unread = replace(RESOLVED, resolution=replace(RESOLUTION, read=None))
    assert resolution.carries(unread, NOW, careful=False) is None
    no_verdict = replace(RESOLVED, reads=(replace(READ, verdict=None, no_answer=True),))
    assert resolution.carries(no_verdict, NOW, careful=False) is None
    must = replace(REVIEWED, findings=(), counts=Counts(must_fix=1), to_file=())
    left = replace(RESOLVED, reviews=(must, RESOLUTION_READ))
    assert resolution.carries(left, NOW, careful=False) is None


def test_a_resolution_carries_no_verdict_across_proposals() -> None:
    # the merge agent said merge for TIP; the conflict met OTHER, which the builder resolved
    crossed = replace(RESOLVED, resolution=replace(RESOLUTION, before=OTHER))
    assert resolution.carries(crossed, NOW, careful=False) is None
    assert not resolution.tip_carries(crossed, NOW, careful=False)


# The proposal on the moved base, whose reasons' words the owner saw, and one whose words
# changed; his approval of the tip before, by the digest of those words (no keys).
NEXT = replace(PROPOSED, tip=NEW, base=MOVED)
REWORDED = replace(NEXT, reasons=("another",))
OWNER = Standing(
    tip=TIP,
    reasons_digest=merge_texts.digest_of(NEXT.reasons, NEXT.contract),
    by_act="owner",
    at=MOMENT,
)


def test_the_owners_merge_stands_while_the_change_and_its_reasons_stay() -> None:
    landing = replace(MOVED_ON, standing=OWNER)
    carried = carry.proposed_carries(landing, NOW)
    assert carried
    assert merge_approval.judged(Landing(), NEXT, carried=True) is None
    assert merge_approval.judged(landing, NEXT, carried=carried) == OwnerMerge(
        state="stands", why="the change and its reasons stay"
    )
    assert merge_approval.judged(landing, REWORDED, carried=carried) == OwnerMerge(
        state="ended", why="the reasons it is not green changed"
    )
    assert merge_approval.judged(landing, NEXT, carried=False) == OwnerMerge(
        state="ended",
        why="the previous approval does not cover the change on the new base",
    )
    unshown = merge_approval.judged(
        replace(landing, based=UNSHOWN), NEXT, carried=False
    )
    assert unshown is not None
    assert unshown.why.startswith("the rebase could not be shown to keep the change")


def test_the_owners_merge_of_another_tip_never_stands_for_this_one() -> None:
    landing = replace(MOVED_ON, standing=replace(OWNER, tip=OTHER))
    assert merge_approval.judged(landing, NEXT, carried=True) == OwnerMerge(
        state="ended", why="the change is not the one the owner merged"
    )


def test_the_same_tip_on_a_base_that_went_back_carries_nothing() -> None:
    # the tip proposed before is the tip now, and origin's base went back under it
    landing = replace(MOVED_ON, based=replace(BASED, at=LATER), standing=OWNER)
    assert carry.proposed_carries(landing, world(tip=TIP, base=BASE))
    back = world(tip=TIP, base=OTHER)
    assert not carry.proposed_carries(landing, back)
    assert carry.read_carries(landing, back) is None
    ended = merge_approval.judged(
        landing, NEXT, carried=carry.proposed_carries(landing, back)
    )
    assert ended is not None
    assert ended.state == "ended"


def test_a_same_tip_that_holds_the_new_base_carries_the_owners_merge_over_its_recheck() -> (
    None
):
    # TIP holds MOVED; its checks ran on BASE, which the proposal names; origin moved to
    # MOVED, the owner's merge was refused for the base, and the recheck took `onto`, which
    # kept the tip, and passed on MOVED
    digest = merge_texts.digest_of(PROPOSED.reasons, PROPOSED.contract)
    approval = Standing(tip=TIP, reasons_digest=digest, by_act="board", at=MOMENT)
    refused = Refused(
        tip=TIP, source="lem", kind="base", by="owner", line="moved", at=MOMENT
    )
    rechecked = {
        "phase": "preparing",
        "standing": approval,
        "refused": refused,
        "checked": replace(CHECKED, base=MOVED, base_tree=OTHER, at=LATER),
    }
    record = opened(**rechecked, based=replace(BASED, base=MOVED, at=LATER))
    now = world(tip=TIP, base=MOVED, base_tree=OTHER)
    made = propose.made(record, now, ())
    assert made.base == MOVED
    proposed, _ = proposal_carry.judged(record, now, made)
    assert proposed.owner_merge == OwnerMerge(
        state="stands", why="the change and its reasons stay"
    )
    # the same tip whose last move of `base` was onto another base carries nothing
    stale = opened(**rechecked, based=replace(BASED, at=LATER))
    ended, _ = proposal_carry.judged(stale, now, made)
    assert ended.owner_merge is not None
    assert ended.owner_merge.state == "ended"


def test_the_proposal_names_the_base_its_checks_ran_on() -> None:
    # the checks ran on BASE, and origin moved to MOVED with no conflict before the proposal
    made = propose.made(
        opened(phase="preparing"), world(base=MOVED, base_in_tip=False), ()
    )
    assert (made.tip, made.base) == (TIP, BASE)


def test_an_ordinary_resolution_read_does_not_take_back_a_careful_round() -> None:
    digest = merge_texts.digest_of(PROPOSED.reasons, PROPOSED.contract)
    approval = Standing(tip=TIP, reasons_digest=digest, by_act="board", at=MOMENT)
    careful = replace(REVIEWED, careful=True, careful_why="the change charges a card")
    record = replace(
        opened(),
        landing=replace(
            RESOLVED, standing=approval, reviews=(careful, RESOLUTION_READ)
        ),
    )
    made, read = proposal_carry.judged(
        record, NOW, replace(PROPOSED, tip=NEW, base=MOVED)
    )
    assert read is None
    assert made.owner_merge is not None and made.owner_merge.state == "ended"


def test_only_git_proof_of_filed_items_extends_the_resolution_carry() -> None:
    last = replace(RESOLUTION_READ, findings=REVIEWED.findings)
    digest = merge_texts.digest_of(PROPOSED.reasons, PROPOSED.contract)
    approval = Standing(tip=TIP, reasons_digest=digest, by_act="board", at=MOMENT)
    record = replace(
        opened(),
        landing=replace(RESOLVED, standing=approval, reviews=(REVIEWED, last)),
    )
    made = replace(PROPOSED, tip=OTHER, base=MOVED)
    after = replace(NOW, tip=OTHER)
    unproved, read = proposal_carry.judged(record, after, made)
    assert read is None
    assert unproved.owner_merge is not None and unproved.owner_merge.state == "ended"
    proved = replace(after, item_chain=(NEW, OTHER))
    carried, read = proposal_carry.judged(record, proved, made)
    assert read is not None and (read.carried_from, read.tip) == (TIP, OTHER)
    assert carried.owner_merge is not None and carried.owner_merge.state == "stands"


def test_the_proposal_names_a_carried_read_only_when_the_rebase_keeps_it() -> None:
    change = replace(PROPOSED, tip=NEW, base=MOVED)
    record = replace(opened(), landing=MOVED_ON)
    carried, read = proposal_carry.judged(record, NOW, change)
    assert read is not None
    assert carried.merge_review_why == "The merge review carries over the clean rebase."
    unshown = replace(record, landing=replace(MOVED_ON, based=UNSHOWN))
    missed, absent = proposal_carry.judged(unshown, NOW, change)
    assert (missed.merge_review, missed.merge_review_why, absent) == (None, None, None)


def test_a_review_of_another_change_cannot_carry_the_proposed_tip() -> None:
    unrelated = replace(PROPOSED, tip=OTHER)
    landing = replace(MOVED_ON, proposed=unrelated)
    assert carry.source(landing, NOW) == TIP
    assert not carry.proposed_carries(landing, NOW)


def test_a_resolution_requires_a_read_of_the_attempt_recorded_for_it() -> None:
    for missing in (
        replace(RESOLUTION_READ, attempt=RESOLUTION_READ.attempt + 1),
        replace(RESOLUTION_READ, of="change"),
    ):
        record = replace(RESOLVED, reviews=(REVIEWED, missing))
        assert not resolution.tip_carries(record, NOW, careful=False)


def test_a_left_out_commit_is_named_when_git_gives_no_path() -> None:
    left = replace(UNSHOWN, unshown_paths=(), unshown_commits=(OTHER,))
    said = rebased.why_unshown(left)
    assert said is not None and "differs in no path;" in said


def test_only_the_latest_resolution_read_can_hold_a_merge_across_the_conflict() -> None:
    first = replace(REVIEWED, attempt=1, tip=OTHER)
    second = replace(REVIEWED, attempt=2)
    last = replace(RESOLUTION_READ, attempt=3)
    repaired = replace(RESOLUTION, read=3)
    landing = replace(RESOLVED, resolution=repaired, reviews=(first, second, last))
    assert resolution.tip_carries(landing, NOW, careful=False)
    assert not resolution.tip_carries(
        replace(landing, reviews=(last,)), NOW, careful=False
    )
    assert not resolution.tip_carries(
        replace(landing, reviews=(first, second)), NOW, careful=False
    )


def test_an_approved_red_recheck_stands_after_the_repair_gets_a_new_review() -> None:
    approval = Standing(
        tip=TIP,
        reasons_digest=merge_texts.digest_of(PROPOSED.reasons, PROPOSED.contract),
        by_act="board",
        at=MOMENT,
    )
    refused = Refused(
        tip=NEW, source="lem", kind="rule", by="owner", line="red", at=MOMENT
    )
    record = opened(
        standing=approval,
        refused=refused,
        based=UNSHOWN,
        reviews=(replace(REVIEWED, tip=NEW),),
    )
    proposed, read = proposal_carry.judged(
        record, NOW, replace(PROPOSED, tip=NEW, base=MOVED)
    )
    assert proposed.owner_merge == OwnerMerge(
        state="stands", why="the change and its reasons stay"
    )
    assert read is None


def test_a_clean_conflict_can_carry_owner_approval_without_a_merge_agent_verdict() -> (
    None
):
    approval = Standing(
        tip=TIP,
        reasons_digest=merge_texts.digest_of(PROPOSED.reasons, PROPOSED.contract),
        by_act="board",
        at=MOMENT,
    )
    record = replace(opened(), landing=replace(RESOLVED, standing=approval, reads=()))
    proposed, read = proposal_carry.judged(
        record, NOW, replace(PROPOSED, tip=NEW, base=MOVED)
    )
    assert proposed.owner_merge == OwnerMerge(
        state="stands", why="the change and its reasons stay"
    )
    assert (proposed.merge_review, proposed.merge_review_why, read) == (
        None,
        None,
        None,
    )


def test_a_merge_read_carries_no_call_over_a_change_of_the_one_lab_setting() -> None:
    new = replace(PROPOSED, tip=NEW, base=MOVED)
    same = replace(opened(), landing=RESOLVED)
    assert proposal_carry.judged(same, NOW, new)[1] is not None
    # the part was proposed under "owner", and the setting says "agent" now: who merges is
    # judged again by a fresh merge read
    before = replace(RESOLVED, proposed=replace(PROPOSED, one_lab="owner"))
    proposed, read = proposal_carry.judged(replace(opened(), landing=before), NOW, new)
    assert read is None
    assert proposed.merge_review is None


# Two clean rebases after the proposal of A2, a rebase of the reviewed tip TIP: origin moved
# from AT_A2 to AT_A3, Lem rebased A2 to A3, then onto MOVED, A3 to NEW (a4). The review of TIP
# carried over each rebase, but no proof of `proposed_carries` joins A2 to NEW.
A2 = "5" * 40
A3 = "6" * 40
AT_A2 = "7" * 40
TWICE = replace(CARRIED, before=A3, reviewed=TIP)
GREEN_A2 = replace(PROPOSED, tip=A2, base=AT_A2, reason_keys=())
MERGE_A2 = replace(READ, tip=A2, base=AT_A2)
TWO_ON = Landing(reviews=(REVIEWED,), reads=(MERGE_A2,), based=TWICE, proposed=GREEN_A2)
HIS_A2 = Standing(
    tip=A2,
    reasons_digest=merge_texts.digest_of(GREEN_A2.reasons, GREEN_A2.contract),
    by_act="board",
    at=MOMENT,
    reason_keys=(),
)
AT_A4 = replace(GREEN_A2, tip=NEW, base=MOVED)


def test_his_approval_of_the_tip_proposed_before_carries_by_gits_merge_of_it_alone() -> (
    None
):
    his = replace(TWO_ON, standing=HIS_A2)
    assert carry.approved_tip(his) == A2
    assert not carry.proposed_carries(his, NOW)
    assert carry.proposed_carries(his, NOW, onto=True)
    # with no approval of his, or his approval of another tip, git's merge counts for nothing
    for other in (TWO_ON, replace(TWO_ON, standing=replace(HIS_A2, tip=TIP))):
        assert carry.approved_tip(other) is None
        assert not carry.proposed_carries(other, NOW, onto=True)
    assert carry.approved_tip(replace(his, proposed=None)) is None


def test_a_merge_read_with_no_approval_of_his_carries_nothing_over_two_clean_rebases() -> (
    None
):
    # a green proposal at A2, the merge agent's `merge`, no word of the owner's
    record = replace(opened(), landing=TWO_ON)
    for onto in (False, True):
        assert carry.read_carries(TWO_ON, NOW, onto=onto) is None
        proposed, read = proposal_carry.judged(record, NOW, AT_A4, onto=onto)
        assert read is None
        assert (proposed.merge_review, proposed.owner_merge) == (None, None)


def test_an_approved_change_of_the_criteria_ends_his_approval_and_carries_no_read() -> (
    None
):
    record = replace(opened(), landing=replace(TWO_ON, standing=HIS_A2))
    # with the same criteria his approval stands at a4, and the merge read carries with it
    kept, read = proposal_carry.judged(record, NOW, AT_A4, onto=True)
    assert kept.owner_merge == OwnerMerge(
        state="stands", why="the change and its reasons stay"
    )
    assert read is not None and read.carried_from == A2
    # the owner approves a change of the criteria before the proposal at a4
    second = Criterion(number=2, text="The logout works.", no_test="it keeps behavior")
    approval = replace(
        APPROVED, number=2, replaces=1, criteria=(*APPROVED.criteria, second)
    )
    criteria = replace(record.task.criteria, criteria=(*APPROVED.criteria, second))
    criteria = replace(criteria, approvals=(*criteria.approvals, approval))
    changed = replace(record, task=replace(record.task, criteria=criteria))
    mark = contract.mark(changed.task)
    assert mark != GREEN_A2.contract
    made = replace(AT_A4, contract=mark)
    ended, read = proposal_carry.judged(changed, NOW, made, onto=True)
    assert ended.owner_merge == OwnerMerge(
        state="ended", why=merge_approval_keys.CRITERIA
    )
    assert read is None
    assert ended.merge_review is None
    approval_after = proposal_carry.approval(changed, NOW, ended, onto=True)
    assert approval_after is None
    landing = changed.landing
    assert landing is not None
    after = replace(
        changed,
        landing=replace(landing, proposed=ended, standing=approval_after, pushed=NEW),
    )
    # the merge is the merge agent's now, and no read of a4 lets it go
    assert merge.authority(after, NOW) is not None


# The merge agent's call on a moved base: its sentence on the base, and its reason for the call.
BASE_SAYS = "The one commit that moved touches only the wake duties."
CALL_SAYS = "The request is not green, so the merge is yours."
SAFE_CALL = replace(
    READ, verdict="call", base_call="safe", why=BASE_SAYS, verdict_why=CALL_SAYS
)
# The same call as Lem 0.4.25 wrote it, and its carry over a clean rebase as Lem 0.4.25's
# `carry.moved` wrote it: the base sentence in `why`, and no call.
OLD_CALL = replace(SAFE_CALL, verdict_why=None)
OLD_CARRY = MergeRead(
    tip=NEW,
    base=MOVED,
    base_tree=OTHER,
    verdict="call",
    why=BASE_SAYS,
    carried_from=TIP,
    at=LATER,
)


def test_a_carried_call_on_a_moved_base_holds_the_verdicts_reason_and_not_the_base_sentence() -> (
    None
):
    found = carry.read_carries(replace(MOVED_ON, reads=(SAFE_CALL,)), NOW)
    assert found is not None
    assert (found.base_call, found.why, found.verdict_why) == (
        None,
        CALL_SAYS,
        CALL_SAYS,
    )
    assert merge_why.verdict_why(found, (SAFE_CALL, found)) == CALL_SAYS
    assert merge_why.base_why(found) is None


def test_a_new_carry_whose_reason_is_an_earlier_base_sentence_keeps_its_reason() -> (
    None
):
    earlier = replace(READ, base=MOVED, base_call="safe", why=BASE_SAYS)
    said = replace(READ, why=BASE_SAYS)
    found = carry.read_carries(replace(MOVED_ON, reads=(earlier, said)), NOW)
    assert found is not None
    assert (found.why, found.verdict_why) == (BASE_SAYS, BASE_SAYS)
    assert merge_why.verdict_why(found, (earlier, said, found)) == BASE_SAYS


def test_a_carry_of_lem_0_4_25_of_a_safe_call_and_a_carry_of_it_give_no_reason() -> (
    None
):
    again = replace(OLD_CARRY, tip="3" * 40, carried_from=NEW)
    reads = (OLD_CALL, OLD_CARRY, again)
    assert merge_why.verdict_why(OLD_CARRY, reads) is None
    assert merge_why.verdict_why(again, reads) is None
    found = carry.moved(OLD_CARRY, replace(NOW, tip="3" * 40, now=LATER), reads)
    assert (found.why, found.verdict_why, found.carried_from) == (None, None, NEW)
    assert merge_why.verdict_why(found, (*reads, found)) is None


def test_a_carry_of_lem_0_4_25_of_a_read_on_a_base_that_did_not_move_gives_its_why() -> (
    None
):
    plain = replace(READ, why="The checks cover the change.")
    carried = replace(OLD_CARRY, verdict="merge", why=plain.why)
    reads = (OLD_CALL, plain, carried)
    assert merge_why.verdict_why(carried, reads) == "The checks cover the change."
