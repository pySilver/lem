"""The list of reasons at the review's stop and the owner's one merge answer
(`docs/plans/2026-12-10-stop-merge-answer-merges-once.md`, task 1; criteria 1, 3 and 5): the
write of the round that stops the task keeps every reason the pull request is not green then,
his answer "merge with the findings filed" keeps the key of each and the number of his "who
merges the task" decisions, and the grant at the proposal takes the listed reasons beside the
must-fix, so that an autonomous task merges on his one answer, a reason that came after it asks
him again, and his own later word that he reviews the task holds the merge, also in the second
of Lem's own mark."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from fakes.git import ModelGit
from lem.app.landing import review_changes
from lem.app.tasks import where as places_of_tasks
from lem.model.decisions import log, marks
from lem.model.landing import (
    careful,
    merge_approval,
    merge_approval_keys,
    propose,
    propose_careful,
    review_stop,
    stop_grant,
    stop_list,
)
from lem.model.landing import stop_answer as answer_rule
from lem.model.landing.propose_facts import Facts, Settings
from lem.model.task import merge_mark
from lem.records.decisions import Taken
from lem.records.landing.propose import MergeRead
from lem.records.landing.record import Landing
from lem.records.landing.review import Filed
from lem.store import tasks
from unit.landing.test_review_stop import SLUG, at, pr_242
from unit.landing.test_stop_merge import (
    AFTER,
    ANSWERED,
    GREEN_ITEM,
    ITEMS,
    PICTURES_ITEM,
    TIP,
    after_items,
    answer,
    facing,
    ports_of,
    stopped,
)
from unit.landing.worlds import BASE, BRANCH, CHECKED, TREE, world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

    from lem.model.landing.merge_said import Verdict
    from lem.model.landing.world import World
    from lem.records.base import Moment
    from lem.records.record import Record

# Decision 3 of export-notes-in-order, which the dialectic took without the owner.
ORDER = Taken(
    id=3,
    at=at(2),
    what="the order of the notes",
    chose="keep the notes in the order of their dates",
    why="the dates are the order a reader expects",
    by="dialectic",
)
# A decision that came after his answer.
LATER = Taken(
    id=4,
    at=at(12),
    what="the name of the export",
    chose="notes.md",
    why="one file a reader opens",
    by="dialectic",
)
NO_EDITS = careful.Edits()
# The words of the three reasons of the stop of round 3, as the owner reads them.
MUST_FIX = "the review left 2 must-fix"
UNAPPROVED = (
    "the owner did not approve the criteria: they were approved on "
    f"{at(0).date().isoformat()} while the task ran without the owner"
)
DECIDED = (
    'decision 3 was taken without the owner (the order of the notes): "keep the notes in '
    'the order of their dates", by the dialectic'
)


def alone(record: Record, *decisions: Taken) -> Record:
    """The task of `record` run autonomous: opened with `--auto`, its criteria approved
    without the owner, and `decisions` on record."""
    task = record.task
    approvals = tuple(replace(one, by="alone") for one in task.criteria.approvals)
    return replace(
        record,
        task=replace(
            task,
            autonomous=True,
            mode="alone",
            criteria=replace(task.criteria, approvals=approvals),
            decisions=(*task.decisions, *decisions),
        ),
    )


def recorded(before: Record, tip: str) -> Record:
    """The record after the write of round 3, which read `tip` and stops the task."""
    third = (stopped(tip).landing or Landing()).reviews[-1]
    return review_changes.recorded(
        before, review=third, world=world(tip=tip), edits=NO_EDITS
    )


def stopped_alone(tip: str = TIP) -> Record:
    """The autonomous task of PR 242 with decision 3 of the dialectic, stopped at round 3
    by the write of that round, which read `tip`."""
    before = pr_242(reviews=(), checked=replace(CHECKED, tip=tip))
    return recorded(alone(before, ORDER), tip)


def answered(record: Record, now: Moment = ANSWERED) -> Record:
    """The record after the owner's merge answer to round 3 at `now`, with the items of the
    round at `AFTER` over the reviewed `TIP`, as `lem land answer` records them."""
    landing = record.landing or Landing()
    places = (
        Filed(finding="m3.1", disposition="item", path=GREEN_ITEM, worth="later"),
        Filed(finding="m3.2", disposition="item", path=PICTURES_ITEM, worth="later"),
    )
    checked = replace(CHECKED, tip=TIP, items_after=ITEMS)
    record = replace(record, landing=replace(landing, filed=places, checked=checked))
    return answer_rule.merged(record, 3, now, AFTER)


def opened(record: Record, now: World) -> Record:
    """The record after `propose`, with his approval that the answer grants, when any."""
    proposed = propose.made(record, now, ())
    standing = stop_grant.granted(record, now, proposed)
    landing = record.landing or Landing()
    return replace(
        record,
        task=replace(record.task, status="open"),
        landing=replace(landing, phase="open", proposed=proposed, standing=standing),
    )


def merge_read(record: Record, verdict: Verdict, minute: int = 20) -> Record:
    """The record with the merge agent's read of the proposed tip on origin's base at minute
    `minute`, whose verdict is `verdict`: his approval stands only on a read that says merge
    (task 2, `merge_approval_keys.merge_read`)."""
    landing = record.landing or Landing()
    proposed = landing.proposed
    assert proposed is not None
    read = MergeRead(
        tip=proposed.tip,
        base=BASE,
        base_tree=TREE,
        verdict=verdict,
        why=f"Verdict: {verdict}.",
        at=at(minute),
    )
    return replace(record, landing=replace(landing, reads=(*landing.reads, read)))


def his_word(record: Record, now: Moment) -> Record:
    """The record with the owner's word that he reviews the task, logged at `now`."""
    asked = log.Logged(
        what=marks.REVIEW, chose=marks.REVIEWER, why="I review this one", by="owner"
    )
    return log.logged(record, asked=asked, now=now)


# ---- the list at the stop ----


def test_criterion_1_the_write_of_the_round_that_stops_keeps_every_reason_with_its_key() -> (
    None
):
    record = stopped_alone()
    landing = record.landing or Landing()
    assert record.task.hold is not None
    listed = stop_list.of_round(landing, 3)
    assert listed is not None
    assert stop_list.current(landing) == listed
    assert [(one.key.kind, one.key.subject) for one in listed.reasons] == [
        ("must-fix", f"{TIP} 3 {at(3).isoformat()}"),
        ("approved-alone", "1"),
        ("decision", "3"),
    ]
    assert [one.text for one in listed.reasons] == [MUST_FIX, UNAPPROVED, DECIDED]


def test_a_later_write_of_the_round_s_hold_keeps_the_first_list() -> None:
    record = stopped_alone()
    first = (record.landing or Landing()).stop_lists
    later = replace(
        record, task=replace(record.task, hold=None, decisions=(ORDER, LATER))
    )
    held = review_stop.blocked(later, at(20))
    assert held.task.hold is not None
    assert (held.landing or Landing()).stop_lists == first
    again = answer_rule.held_again(held, "the push was refused", at(21))
    assert (again.landing or Landing()).stop_lists == first
    assert (
        stop_list.kept(later, world(now=at(22)), NO_EDITS).landing or Landing()
    ).stop_lists == first


def test_decision_7_the_list_gives_the_fast_reason_of_a_settings_edit_the_proposal_s_key() -> (
    None
):
    facts = Facts(
        changed=(careful.SETTINGS_FILE,),
        settings=Settings(before="[flow]\n", after='[flow]\ntopics = ["money"]\n'),
    )
    record = stopped(TIP)
    now = world(tip=TIP)
    listed = stop_list.made(record, now, propose_careful.edited(facts))
    made = propose.made(record, now, propose_careful.why(record, facts))
    fast = [one.key for one in listed if one.key.kind == "fast"]
    assert fast
    assert fast == [key for key in made.reason_keys or () if key.kind == "fast"]


# ---- criterion 1: one answer merges an autonomous task ----


def test_criterion_1_his_merge_answer_merges_an_autonomous_task_with_no_second_question(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    git = ModelGit.init(tmp_path, {"login.py": b"enabled = True\n"})
    space = workspace(tmp_path)
    parent = git.fetched["main"]
    tree = {**git.objects[parent].tree, "login.py": b"enabled = False\n"}
    tip = git.branches[BRANCH] = git.store(tree, (parent,), "fix: the login")
    path = places_of_tasks.worktree(space, SLUG)
    git.worktree_add(space.checkout, path, BRANCH, "main")
    (path / ".git").write_text("gitdir: elsewhere\n")
    made = stopped_alone(tip)
    assert made.task.owner_review is None
    tasks.create(space.state, made)
    facing(monkeypatch, git)

    after = answer(space, ports_of(git))

    landing = after.landing or Landing()
    pushed = git.branches[BRANCH]
    kept = landing.answers[-1]
    assert kept.listed == stop_list.keys(made.landing or Landing(), 3)
    # the answer's own push wrote Lem's mark of a task that runs without him, before his answer
    assert (after.task.owner_review, kept.review_count) == (ANSWERED, 1)
    now = after_items(tip=pushed, item_chain=(tip, pushed), now=at(30))
    proposal = merge_read(opened(after, now), "merge")
    proposed = (proposal.landing or Landing()).proposed
    assert proposed is not None
    assert not proposed.green
    assert len(proposed.reasons) == 3
    standing = merge_approval.stands(proposal, now).standing
    assert standing is not None
    assert (standing.by_act, standing.review_count) == ("stop-answer", 1)


# ---- criterion 3: a reason his answer did not see asks him ----


def test_criterion_3_a_decision_after_his_answer_is_not_one_he_approved() -> None:
    record = answered(stopped_alone())
    now = after_items()
    assert stop_grant.granted(record, now, propose.made(record, now, ())) is not None

    later = replace(record, task=replace(record.task, decisions=(ORDER, LATER)))
    proposed = propose.made(later, now, ())
    assert stop_grant.granted(later, now, proposed) is None
    assert proposed.reasons[-1].startswith("decision 4 was taken without the owner")
    kept = (later.landing or Landing()).answers[-1]
    assert merge_approval_keys.new(kept.listed or (), proposed.reason_keys or ()) == (
        "a reason it is not green is not one the owner approved (decision: 4)"
    )


def test_an_answer_with_no_list_approves_the_must_fix_only() -> None:
    record = answered(alone(stopped(TIP)))
    kept = (record.landing or Landing()).answers[-1]
    assert kept.listed is None
    now = after_items()
    assert stop_grant.granted(record, now, propose.made(record, now, ())) is None


# ---- criterion 5: his own word holds the merge ----


def test_criterion_5_his_word_logged_in_the_second_of_lem_s_mark_holds_his_approval() -> (
    None
):
    record = merge_mark.autonomous(stopped_alone(), ANSWERED)
    record = answered(record, ANSWERED)
    now = after_items()
    proposal = merge_read(opened(record, now), "merge")
    assert merge_approval.stands(proposal, now).standing is not None

    heard = his_word(proposal, ANSWERED)
    assert heard.task.owner_review == record.task.owner_review == ANSWERED
    assert merge_approval_keys.heard(heard) == merge_approval_keys.REVIEWS
    assert merge_approval.stands(heard, now).standing is None


def test_criterion_5_with_the_owner_his_answer_merges_and_his_later_word_holds_it() -> (
    None
):
    record = answered(stopped(TIP))
    now = after_items()
    proposal = merge_read(opened(record, now), "merge")
    assert merge_approval.stands(proposal, now).standing is not None
    heard = his_word(proposal, at(11))
    assert merge_approval.stands(heard, now).why == merge_approval_keys.REVIEWS


def test_an_approval_of_the_old_form_with_no_count_is_judged_by_its_moment() -> None:
    record = opened(answered(stopped(TIP)), after_items())
    landing = record.landing or Landing()
    standing = landing.standing
    assert standing is not None
    old = replace(standing, review_count=None, review_seen=at(9))
    marked = replace(
        record,
        task=replace(record.task, owner_review=at(9)),
        landing=replace(landing, standing=old),
    )
    assert merge_approval_keys.heard(marked) is None
    assert merge_approval_keys.heard(his_word(marked, at(9))) is None
    assert merge_approval_keys.heard(his_word(marked, at(11))) == (
        merge_approval_keys.REVIEWS
    )
