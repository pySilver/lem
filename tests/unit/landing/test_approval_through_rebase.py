"""The owner's approval through a moved base and a rebase with no conflict (his ruling of
2026-11-25): it stands after the extra run, and it holds the front of the merge line while that
run goes. Three cases of 2026-11-30 broke it, each held here by the rule that broke it:

- `base` judged the carry from git's merge of the reviewed tip, so a commit `file` made after
  the review (the backlog items of its defects) made the merge differ from the rebased tip, and
  the proposal ended his approval (pull requests 118 and 123);
- the checks on the rebased tip wrote the lowered bar again without the review's word on it,
  so the reasons he saw changed in their words alone (pull request 119);
- the front read the ended judgment of the proposal before his newer word as the end of that
  word, so another task merged during the run (pull request 125 merged while 123 ran).
"""

import dataclasses
from datetime import timedelta
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest
from msgspec.structs import replace

from lem.app.landing import (
    base,
    checks_bar,
    checks_judge,
    checks_output,
    checks_ready,
    checks_verdict,
)
from lem.model.criteria import contract
from lem.model.landing import (
    bar,
    carry,
    green_checks,
    merge_front,
    review_cover,
)
from lem.records.landing.checks import ChangeSize, Checked, Lowered, Outcome
from lem.records.landing.merge import Refused
from lem.records.landing.propose import OwnerMerge
from lem.records.landing.record import Landing
from lem.records.landing.review import Named, Reviewed
from unit.landing import filed_story
from unit.landing.merges import opened
from unit.landing.test_base_rebuild import Here
from unit.landing.test_carry import CARRIED, NEW
from unit.landing.test_merge_front import rechecking, task_c
from unit.landing.worlds import BASED, CHECKED, MOMENT, REVIEWED, RULES, world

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
LOWERED = Lowered(
    path="tests/unit/guides/test_guides.py",
    how="1 assertion(s) fewer",
    reason="the case is removed on the owner's word.",
    reviewer="the reason holds: the owner's word says the 800 is no hard limit",
)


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


# The review's word on the bar as the review attempt keeps it (`Reviewed.lowered`), and the bar
# of the run before with no word on it: the word is the review's alone.
WORDED = replace(
    REVIEWED,
    lowered=(Named(name=LOWERED.path, why=LOWERED.reviewer or "", holds=True),),
)
UNWORDED = replace(LOWERED, reviewer=None)
# The tip `file` made after the review, and a tip with a commit nobody reviewed.
FILED_TIP = "5" * 40
UNREVIEWED = "7" * 40


def landing_checks(
    folder: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    checked: Checked | None,
    reviews: tuple[Reviewed, ...] = (WORDED,),
    **seen: object,
) -> Here:
    """The extra run of the checks, by default on the tip a clean rebase made of the reviewed
    tip, the review carried over it, from the record with `checked` and `reviews`, in the world
    with `seen` over it; the change's bar is lowered in the same file as before, with the
    builder's same reason, and git's readers of the bar and the size give that."""
    found = bar.BarRead(
        lowered=(bar.Mark(path=LOWERED.path, what=LOWERED.how, reason=LOWERED.reason),)
    )
    monkeypatch.setattr(checks_bar, "lowered_of", lambda *_: found)
    monkeypatch.setattr(checks_bar, "size_of", lambda *_: ChangeSize(files=1, lines=4))
    git = SimpleNamespace(merge_base=lambda _where, _tip, onto: onto)
    based = seen.pop("based", CARRIED)
    record = opened(based=based, checked=checked, reviews=reviews, phase="preparing")
    return Here(
        ports=cast("wiring.Ports", SimpleNamespace(git=git)),
        workspace=cast("Workspace", SimpleNamespace(state=folder)),
        record=record,
        world=world(**{"base": CARRIED.base, "tip": NEW, "rules": RULES, **seen}),
        place=folder,
    )


def judgment_of(context: Here) -> checks_verdict.Judgment:
    """The judgment of a run, built on the record the run started from (`checks_verdict.
    judged`)."""
    mark = contract.mark(context.record.task)
    return checks_verdict.Judgment(
        context=context, began=LATER, contract=mark, started=context
    )


def held(context: Here, monkeypatch: pytest.MonkeyPatch) -> tuple[bool | None, ...]:
    """The review's verdict on each mark of the run's lowered bar."""
    judgment = judgment_of(context)
    cleared = checks_ready.began(context.record, at=LATER)
    monkeypatch.setattr(checks_verdict.tasks, "read", lambda *_: cleared)
    assert judgment.reread() is None
    verdict = judgment.barred(context.world.tip or "")
    return tuple(one.holds for one in verdict.run.lowered)


def ran(context: Here, monkeypatch: pytest.MonkeyPatch) -> tuple[str, ...]:
    """The lines of the run's lowered bar, in the order of a real run (`checks_step.act`): the
    judgment is built on the record the run started from, `began` clears its `checked` in the
    store, and `reread` takes that cleared record before `barred`."""
    judgment = judgment_of(context)
    cleared = checks_ready.began(context.record, at=LATER)
    monkeypatch.setattr(checks_verdict.tasks, "read", lambda *_: cleared)
    assert judgment.reread() is None
    assert (judgment.context.record.landing or Landing()).checked is None
    verdict = judgment.barred(context.world.tip or "")
    return tuple(map(green_checks.lowered_line, verdict.run.lowered))


SAID = (green_checks.lowered_line(LOWERED),)
UNSAID = (green_checks.lowered_line(UNWORDED),)


def test_the_run_after_a_clean_rebase_keeps_the_reviews_word_on_the_lowered_bar(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checked = replace(CHECKED, lowered=(UNWORDED,))
    context = landing_checks(tmp_path, monkeypatch, checked=checked)
    assert ran(context, monkeypatch) == SAID
    assert held(context, monkeypatch) == (True,)


def test_a_run_on_a_tip_the_review_does_not_cover_gives_the_bar_no_word(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checked = replace(CHECKED, lowered=(LOWERED,))
    context = landing_checks(tmp_path, monkeypatch, checked=checked, tip=UNREVIEWED)
    assert ran(context, monkeypatch) == UNSAID


def test_a_run_on_the_tip_file_made_after_the_review_keeps_its_word_with_no_rebase(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checked = replace(CHECKED, lowered=(UNWORDED,), items_after=(filed_story.ITEM,))
    context = landing_checks(
        tmp_path,
        monkeypatch,
        checked=checked,
        based=BASED,
        tip=FILED_TIP,
        base=BASED.base,
        item_chain=(CHECKED.tip, FILED_TIP),
    )
    assert ran(context, monkeypatch) == SAID
    unproven = landing_checks(
        tmp_path, monkeypatch, checked=checked, based=BASED, tip=FILED_TIP
    )
    assert ran(unproven, monkeypatch) == UNSAID


def test_a_task_the_release_before_reviewed_keeps_the_word_its_checks_kept(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checked = replace(CHECKED, lowered=(LOWERED,))
    context = landing_checks(
        tmp_path, monkeypatch, checked=checked, reviews=(REVIEWED,)
    )
    assert ran(context, monkeypatch) == SAID


def cut(_: checks_verdict.Judgment) -> None:
    """A stop in the first command, after the criteria's check and the bar."""
    raise checks_output.Cut(15, b"", ())


def stopped_in_the_commands(
    context: Here, monkeypatch: pytest.MonkeyPatch, judgment: object = cut
) -> Checked:
    """The run stopped where `judgment` stands in for a step of the judgment: by default in its
    first command, with the criteria's check passed and no test in it."""
    with monkeypatch.context() as during:
        during.setattr(checks_judge, "criteria_run", lambda *_: (None, None))
        during.setattr(checks_verdict.Judgment, "commanded", judgment)
        return checks_verdict.judged(context, LATER).run


def test_a_run_stopped_after_it_began_keeps_the_word_for_the_retry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checked = replace(CHECKED, lowered=(LOWERED,))
    context = landing_checks(
        tmp_path, monkeypatch, checked=checked, reviews=(REVIEWED,)
    )
    stopped = stopped_in_the_commands(context, monkeypatch)
    assert stopped.outcome == "stopped"
    assert stopped.lowered == (LOWERED,)
    record = context.record
    retried = replace(
        record, landing=replace(landing_of_record(record), checked=stopped)
    )
    again = dataclasses.replace(context, record=retried)
    assert ran(again, monkeypatch) == SAID


def red_command(_: checks_verdict.Judgment) -> tuple[Outcome, ...]:
    """The first command fails, after the criteria's check and the bar."""
    return (
        Outcome(command="false", exit=1, last="", output="checks/1.log", passed=False),
    )


def test_a_red_run_keeps_no_word_on_the_bar_for_the_retry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checked = replace(CHECKED, lowered=(LOWERED,))
    context = landing_checks(
        tmp_path, monkeypatch, checked=checked, reviews=(REVIEWED,)
    )
    red = stopped_in_the_commands(context, monkeypatch, red_command)
    assert red.outcome == "red"
    assert (red.lowered, red.bar_base, red.size) == ((), None, None)
    record = context.record
    retried = replace(record, landing=replace(landing_of_record(record), checked=red))
    again = dataclasses.replace(context, record=retried)
    # the review of the release before kept its word in its run of the checks alone, and a
    # red run keeps none, as when the bar was read after the commands
    assert ran(again, monkeypatch) == UNSAID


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
