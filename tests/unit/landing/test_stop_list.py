"""The list of reasons at the review's stop and the owner's one merge answer
(`docs/plans/2026-12-10-stop-merge-answer-merges-once.md`, task 1; criterion 1): the
write of the round that stops the task keeps every reason the pull request is not green then,
his answer "merge with the findings filed" keeps the key of each and the number of his "who
merges the task" decisions, and the grant at the proposal takes the listed reasons beside the
must-fix, so that an autonomous task merges on his one answer, a reason that came after it asks
him again, and his own later word that he reviews the task holds the merge, also in the second
of Lem's own mark."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from fakes.git import ModelGit
from lem.app.tasks import where as places_of_tasks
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
from lem.records.landing.record import Landing
from lem.store import tasks
from unit.landing.notes_in_order import (
    DECIDED,
    LATER,
    MUST_FIX,
    NO_EDITS,
    ORDER,
    UNAPPROVED,
    alone,
    answered,
    his_word,
    merge_read,
    opened,
    stopped_alone,
)
from unit.landing.test_review_stop import SLUG, at
from unit.landing.test_stop_merge import (
    ANSWERED,
    TIP,
    after_items,
    answer,
    facing,
    ports_of,
    stopped,
)
from unit.landing.worlds import BRANCH, world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    import pytest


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


# ---- a reason his answer did not see asks him ----


def test_a_decision_after_his_answer_is_not_one_he_approved() -> None:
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


# ---- his own word holds the merge ----


def test_his_word_logged_in_the_second_of_lem_s_mark_holds_his_approval() -> None:
    record = merge_mark.autonomous(stopped_alone(), ANSWERED)
    record = answered(record, ANSWERED)
    now = after_items()
    proposal = merge_read(opened(record, now), "merge")
    assert merge_approval.stands(proposal, now).standing is not None

    heard = his_word(proposal, ANSWERED)
    assert heard.task.owner_review == record.task.owner_review == ANSWERED
    assert merge_approval_keys.heard(heard) == merge_approval_keys.REVIEWS
    assert merge_approval.stands(heard, now).standing is None


def test_with_the_owner_his_answer_merges_and_his_later_word_holds_it() -> None:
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
