"""The owner's approval through a moved base and a rebase with no conflict (his ruling of
2026-11-25): it stands after the extra run, and it holds the front of the merge line while that
run goes. Three cases of 2026-11-30 broke it, each held here by the rule that broke it:

- `base` judged the carry from git's merge of the reviewed tip, so a commit `file` made after
  the review (the backlog items of its defects) made the merge differ from the rebased tip, and
  the proposal ended his approval (pull requests 118 and 123);
- the checks on the rebased tip wrote the lowered bar again without the review's word on it,
  so the reasons he saw changed in their words alone (pull request 119); the checks write no
  bar now, and the review's list, which the rebase carries, stands through the run;
- the front read the ended judgment of the proposal before his newer word as the end of that
  word, so another task merged during the run (pull request 125 merged while 123 ran).

Two more of 2026-12-03 and 2026-11-30 broke it, held by git's merge of the tip he approved onto
the base now (`carry.proposed_carries`, `onto`): his approval of a tip that no review covers
ended at one clean rebase (pull request 192), and his approval that one proposal carried ended
after two more clean rebases before the next. A repair after a red run on the new base still
ends it (the plan of 2026-12-06, criteria 1 to 3).
"""

import dataclasses
from datetime import timedelta
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest
from msgspec.structs import replace

from lem.app.landing import (
    base,
    checks_judge,
    checks_output,
    checks_ready,
    checks_verdict,
    propose_made,
)
from lem.model.landing import (
    bar,
    carry,
    merge_front,
    proposal_carry,
    review_cover,
)
from lem.records.landing.checks import ChangeSize, Checked, Lowered, Outcome
from lem.records.landing.merge import Refused
from lem.records.landing.propose import OwnerMerge
from lem.records.landing.record import Landing
from lem.records.landing.review import Named, Reviewed
from unit.landing import filed_story, uncovered_story
from unit.landing.merges import opened
from unit.landing.test_base_rebuild import Here
from unit.landing.test_carry import CARRIED, NEW
from unit.landing.test_merge_front import rechecking, task_c
from unit.landing.worlds import CHECKED, MOMENT, PULL, REVIEWED, RULES, world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app import wiring
    from lem.records.record import Record
    from lem.store.places import Workspace

LATER = MOMENT + timedelta(minutes=3)
STANDS = OwnerMerge(state="stands", why="the change and its reasons stay")
# The proposal of the round before his newer word, which ended his first approval.
ENDED = OwnerMerge(
    state="ended",
    why="the previous approval does not cover the change on the new base",
)
GUIDES = "tests/unit/guides/test_guides.py"


def landing_of(found: filed_story.Proposal) -> Landing:
    """The landing the proposal was judged on."""
    assert found.record.landing is not None
    return found.record.landing


def test_his_approval_stands_over_a_clean_rebase_of_the_items_file_added_after_the_review(
    tmp_path: Path,
) -> None:
    found = filed_story.told(tmp_path, 1)
    assert found.proposed.owner_merge == STANDS
    landing = landing_of(found)
    assert landing.based is not None
    assert (landing.based.carried, landing.based.reviewed) == (
        True,
        landing.reviews[0].tip,
    )
    # no second review is due, and no fresh merge agent reads it
    assert review_cover.covers(landing.reviews[0], landing, found.world)
    assert found.read is not None
    assert found.read.carried_from == landing.reads[0].tip
    assert found.proposed.merge_review == "carried"


def test_a_second_clean_rebase_before_a_new_proposal_still_carries_the_review_and_his_approval(
    tmp_path: Path,
) -> None:
    found = filed_story.told(tmp_path, 2)
    landing = landing_of(found)
    reviewed = landing.reviews[0].tip
    based = landing.based
    assert based is not None
    # neither the tip before the second rebase nor the review's tip is the tip he approved
    assert based.before != landing.reads[0].tip
    assert reviewed != landing.reads[0].tip
    assert (based.carried, based.reviewed) == (True, reviewed)
    assert found.world.proposal_items_from == reviewed
    assert found.proposed.owner_merge == STANDS
    assert review_cover.covers(landing.reviews[0], landing, found.world)
    assert found.read is not None
    assert found.read.carried_from == landing.reads[0].tip
    # git's proof of the proposal's items, and from that review's tip only, is what carries it
    for start in (None, based.before):
        unproven = replace(found.world, proposal_items_from=start)
        assert not carry.proposed_carries(landing, unproven)


def test_git_proves_the_proposed_tip_only_while_its_commits_after_the_review_add_filed_items(
    tmp_path: Path,
) -> None:
    story = filed_story.approved(tmp_path, hand=True)
    landing = story.record.landing
    assert landing is not None and landing.proposed is not None
    git, where = story.git, story.context.worktree
    now = replace(story.context.world, proposal_items_from=None)
    assert filed_story.seen(git, where, story.record, now).proposal_items_from == (
        story.reviewed
    )
    by_hand = replace(landing.proposed, tip=now.tip or "")
    record = replace(story.record, landing=replace(landing, proposed=by_hand))
    assert filed_story.seen(git, where, record, now).proposal_items_from is None
    unfiled = replace(landing, filed=(replace(filed_story.FILED, disposition="seen"),))
    record = replace(story.record, landing=unfiled)
    assert filed_story.seen(git, where, record, now).proposal_items_from is None


@pytest.mark.parametrize("moves", [1, 2])
def test_a_builders_commit_by_hand_after_the_review_still_ends_his_approval(
    tmp_path: Path, moves: int
) -> None:
    found = filed_story.told(tmp_path, moves, hand=True)
    landing = landing_of(found)
    assert landing.based is not None
    assert (landing.based.carried, landing.based.reviewed) == (False, None)
    assert found.proposed.owner_merge == ENDED
    # the review is due again, and the merge agent reads the change again
    assert not review_cover.covers(landing.reviews[0], landing, found.world)
    assert found.read is None
    assert carry.read_carries(landing, found.world) is None


def test_a_stop_between_the_rebase_and_its_record_keeps_the_review_the_mark_names(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    story = filed_story.approved(tmp_path)
    context, after = base.rebased(story.context)
    # the process stops before the record: the next run reads the mark
    noted = story.context.written[-1]
    mark = (noted.landing or Landing()).based
    assert mark is not None
    assert (mark.tip, mark.carried, mark.reviewed) == (
        story.approved,
        False,
        story.reviewed,
    )
    at_mark = world(base=mark.base, tip=mark.tip)
    assert carry.source(noted.landing or Landing(), at_mark) is None
    monkeypatch.setattr(base.base_after, "recovered", lambda _: mark.tip)
    moved = world(base=context.world.base, tip=after.tip, tree=after.tree)
    again = dataclasses.replace(context, record=noted, world=moved)
    found = base.stayed(again)
    assert (found.before, found.reviewed_tip) == (story.approved, story.reviewed)
    based = base.recorded(again, found)
    assert (based.carried, based.reviewed, based.before) == (
        True,
        story.reviewed,
        story.approved,
    )


# The review's word on a lowered bar as the review attempt keeps it (`Reviewed.lowered`), one
# whose reason it does not hold, so that the bar is a reason he saw.
WORDED = replace(
    REVIEWED,
    lowered=(
        Named(
            name=GUIDES,
            line=3,
            what="an assertion of the guide's size is removed",
            reason="the case is removed on the owner's word.",
            holds=False,
            why="the guide still names 800 as its limit",
        ),
    ),
)
# A word of a review of Lem 0.4.17, which did not judge the bar, and the mark the checks of
# that release kept.
OLD_WORD = Named(name=GUIDES, why="the guide still names 800 as its limit", holds=True)
OLD_MARK = Lowered(
    path=GUIDES,
    how="1 assertion(s) fewer",
    reason="the case is removed on the owner's word.",
    reviewer=OLD_WORD.why,
    holds=True,
)


def landing_checks(
    folder: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    checked: Checked | None,
    reviews: tuple[Reviewed, ...] = (WORDED,),
) -> Here:
    """The extra run of the checks on the tip a clean rebase made of the reviewed tip, the
    review carried over it, from the record with `checked` and `reviews`; git's reader of the
    size gives the change's."""
    monkeypatch.setattr(
        checks_judge, "size_of", lambda *_: ChangeSize(files=1, lines=4)
    )
    git = SimpleNamespace(merge_base=lambda _where, _tip, onto: onto)
    record = opened(based=CARRIED, checked=checked, reviews=reviews, phase="preparing")
    return Here(
        ports=cast("wiring.Ports", SimpleNamespace(git=git)),
        workspace=cast("Workspace", SimpleNamespace(state=folder)),
        record=record,
        world=world(base=CARRIED.base, tip=NEW, rules=RULES),
        place=folder,
    )


def passed(_: checks_verdict.Judgment) -> tuple[Outcome, ...]:
    """Each command passes."""
    return (
        Outcome(command="true", exit=0, last="", output="checks/1.log", passed=True),
    )


def cut(_: checks_verdict.Judgment) -> None:
    """A stop in the first command, after the criteria's check."""
    raise checks_output.Cut(15, b"", ())


def red_command(_: checks_verdict.Judgment) -> tuple[Outcome, ...]:
    """The first command fails, after the criteria's check."""
    return (
        Outcome(command="false", exit=1, last="", output="checks/1.log", passed=False),
    )


def run_of(
    context: Here, monkeypatch: pytest.MonkeyPatch, commands: object = passed
) -> Checked:
    """The run of the checks, in the order of a real run (`checks_step.act`): `began` clears
    the record's `checked` in the store, and `reread` takes that cleared record; the commands
    end as `commands` says, the criteria's check passes with no test in it."""
    cleared = checks_ready.began(context.record, at=LATER)
    with monkeypatch.context() as during:
        during.setattr(checks_judge, "criteria_run", lambda *_: (None, None))
        during.setattr(checks_judge, "tree_refusal", lambda *_: None)
        during.setattr(checks_verdict.tasks, "read", lambda *_: cleared)
        during.setattr(checks_verdict.Judgment, "commanded", commands)
        return checks_verdict.judged(context, LATER).run


def after(context: Here, run: Checked) -> Landing:
    """The landing with the run of the checks on record."""
    return replace(landing_of_record(context.record), checked=run)


def test_the_run_after_a_clean_rebase_leaves_the_lowered_bar_as_the_review_judged_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    context = landing_checks(tmp_path, monkeypatch, checked=CHECKED)
    before = bar.reasons(landing_of_record(context.record))
    assert [one.key.subject for one in before] == [GUIDES]
    run = run_of(context, monkeypatch)
    assert (run.outcome, run.lowered, run.size) == (
        "passed",
        (),
        ChangeSize(files=1, lines=4),
    )
    assert bar.reasons(after(context, run)) == before
    # a stopped run and a red one leave it as it was too
    for commands in (cut, red_command):
        ended = run_of(context, monkeypatch, commands)
        assert ended.outcome in {"stopped", "red"}
        assert bar.reasons(after(context, ended)) == before


def test_a_task_the_release_before_reviewed_stays_not_green_after_a_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # its review judged no bar of this release, a held word too: one reason, the same key
    # before and after a run of the checks, until the next review
    old = replace(REVIEWED, lowered=(OLD_WORD,), bar_listed=False)
    checked = replace(CHECKED, lowered=(OLD_MARK,))
    context = landing_checks(tmp_path, monkeypatch, checked=checked, reviews=(old,))
    [before] = bar.reasons(landing_of_record(context.record))
    [now] = bar.reasons(after(context, run_of(context, monkeypatch)))
    assert before == now
    assert now.text == bar.UNJUDGED


def landing_of_record(record: Record) -> Landing:
    """The landing of `record`."""
    assert record.landing is not None
    return record.landing


def test_his_newer_word_holds_the_front_though_the_proposal_before_it_ended_the_older() -> (
    None
):
    front = rechecking()
    landing = front.landing
    assert landing is not None and landing.proposed is not None
    ended = replace(landing.proposed, owner_merge=ENDED)
    stands = replace(landing.standing, at=LATER) if landing.standing else None
    refused = Refused(
        tip=ended.tip, source="lem", kind="base", line="moved", by="owner", at=LATER
    )
    front = replace(
        front,
        landing=replace(landing, proposed=ended, standing=stands, refused=refused),
    )
    assert merge_front.front((task_c(), front)) == "task-a"


def test_his_approval_of_a_tip_no_review_covers_stands_over_a_clean_rebase(
    tmp_path: Path,
) -> None:
    # pull request 192: proposed not green at the commit no review read, his word, Lem's
    # refusal for the moved base, a rebase with no conflict and a green run
    found = uncovered_story.told(tmp_path)
    landing = landing_of(found)
    assert landing.based is not None
    assert landing.based.carried is False  # no review's carry reaches the tip now
    assert not carry.proposed_carries(landing, found.world)
    assert found.proposed.owner_merge == STANDS
    assert found.onto
    assert not found.proposed.green
    # the merge agent's read carries with its real verdict, so no fresh read runs
    assert found.read is not None
    assert (found.read.verdict, found.read.carried_from, found.read.tip) == (
        "call",
        landing.reads[0].tip,
        found.world.tip,
    )
    assert found.proposed.merge_review == "carried"
    approval = proposal_carry.approval(
        found.record, found.world, found.proposed, onto=found.onto
    )
    assert approval is not None
    assert approval.tip == found.world.tip


def proposed_and_refused(found: filed_story.Proposal) -> Record:
    """The record `propose` writes for the proposal `found`, then his merge of its tip
    refused once more for a moved base, and the landing preparing again."""
    approval = proposal_carry.approval(
        found.record, found.world, found.proposed, onto=found.onto
    )
    record = propose_made.opened(
        found.record, made=found.proposed, pull=PULL, read=found.read, approval=approval
    )
    tip = found.proposed.tip
    refused = Refused(
        tip=tip, source="lem", kind="base", line="moved", by="owner", at=LATER
    )
    landing = replace(
        landing_of_record(record), refused=refused, phase="preparing", pushed=tip
    )
    return replace(record, landing=landing)


def test_his_approval_a_proposal_carried_stands_over_two_more_clean_rebases(
    tmp_path: Path,
) -> None:
    # pull request 140: his approval of a1 stands at a2 after one clean rebase; origin's base
    # moves twice before the next proposal, and Lem rebases a2 to a3, then a3 to a4
    story = filed_story.rebased(filed_story.approved(tmp_path))
    first = filed_story.proposal(story)
    assert first.proposed.owner_merge == STANDS
    record = proposed_and_refused(first)
    context = dataclasses.replace(story.context, record=record)
    story = dataclasses.replace(story, context=context)
    story = filed_story.rebased(filed_story.moved_again(story))
    story = filed_story.rebased(filed_story.moved_again(story))
    found = filed_story.proposal(story)
    landing = landing_of(found)
    a2, a4 = first.proposed.tip, found.proposed.tip
    assert len({a2, *story.rebased}) == 3
    assert landing.based is not None and landing.based.before not in {a2, a4}
    # the review's carry alone does not reach a4 from a2: git's merge of a2 onto the base does
    assert not carry.proposed_carries(landing, found.world)
    assert found.proposed.owner_merge == STANDS
    assert found.onto
    assert found.read is not None and found.read.carried_from == a2


def test_a_repair_no_review_read_after_a_red_run_on_the_new_base_ends_his_approval(
    tmp_path: Path,
) -> None:
    # pull request 150: his approval of b1, a red run on the new base, and a builder's
    # repair b3 that changes src/report.py, which no review reads
    found = uncovered_story.repaired(tmp_path)
    landing = landing_of(found)
    assert landing.based is not None
    assert found.proposed.tip not in {landing.based.tip, landing.based.before}
    assert not found.onto
    assert found.proposed.owner_merge == OwnerMerge(
        state="ended", why="the tip changed after the rebase"
    )
    assert found.read is None
    assert found.proposed.merge_review is None
    approval = proposal_carry.approval(
        found.record, found.world, found.proposed, onto=found.onto
    )
    assert approval is None
