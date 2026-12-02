"""The owner's word that he reviews one task before its merge (`Task.owner_review`, written by
`lem decisions log --by owner --what "who merges the task" --chose "the owner"`): the merge is
his at each point he can say it, the one merge rule says so (`merge.authority`), and the pull
request, the owner's rows and the board say why."""

from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from lem.app.landing import pr_head
from lem.app.owner import forge
from lem.board.duties import merge as merge_duty
from lem.board.views import where
from lem.board.views.timeline import moves
from lem.model.decisions import log, marks
from lem.model.landing import (
    careful_words,
    merge,
    merge_approval,
    merge_approval_keys,
    merge_call,
    propose,
)
from lem.model.owner import merging, waiting
from lem.model.owner.looks import Look, MergeBasis
from lem.model.task import part_record
from lem.model.task.parts import Part
from lem.records.decisions import Taken
from lem.records.landing.review import Counts
from lem.records.record import Record
from lem.records.task import Shape
from unit.landing.merges import BY_MERGER, BY_OWNER, code_of, facing, opened
from unit.landing.proposals import full, with_landing
from unit.landing.test_careful_merger import AGENT, careful_open
from unit.landing.test_propose import text_of
from unit.landing.worlds import MOMENT, READ, REVIEWED, TREE, world
from unit.owner import looked

if TYPE_CHECKING:
    from lem.model.landing.world import World

LATER = MOMENT + timedelta(minutes=5)
EARLIER = MOMENT - timedelta(minutes=5)
REVIEW = log.Logged(
    by="owner",
    what=marks.REVIEW,
    chose=marks.REVIEWER,
    why="let me merge this one",
)


def reviewed(record: Record, at: object = MOMENT) -> Record:
    """`record` with his word that he reviews it, said at `at`."""
    return replace(record, task=replace(record.task, owner_review=at))


def approved(record: Record) -> Record:
    """`record` with his approval of its proposal, given at `MOMENT`."""
    landing = record.landing
    assert landing is not None and landing.proposed is not None
    granted = merge_approval.granted(landing.proposed, "board", MOMENT)
    return replace(record, landing=replace(landing, standing=granted))


# ---- the writer ----


def test_his_word_written_by_the_decisions_log_marks_the_task_at_its_newest_moment() -> (
    None
):
    first = log.logged(opened(), asked=REVIEW, now=MOMENT)
    assert first.task.owner_review == MOMENT
    taken = first.task.decisions[-1]
    assert isinstance(taken, Taken)
    assert (taken.what, taken.chose) == ("who merges the task", "the owner")
    again = log.logged(first, asked=REVIEW, now=LATER)
    assert again.task.owner_review == LATER
    # careful stays apart: the word marks no careful, and careful keeps its first moment
    assert again.task.owner_careful is None


@pytest.mark.parametrize(
    "asked",
    [
        replace(REVIEW, by="lead"),
        replace(REVIEW, by="lem"),
        replace(REVIEW, chose="the merge agent"),
        replace(REVIEW, what="who builds the task"),
    ],
    ids=["the lead", "lem", "another pick", "another question"],
)
def test_no_other_decision_sets_the_mark_and_none_clears_it(asked: log.Logged) -> None:
    assert log.logged(opened(), asked=asked, now=MOMENT).task.owner_review is None
    marked = reviewed(opened())
    assert log.logged(marked, asked=asked, now=LATER).task.owner_review == MOMENT


def test_a_part_of_a_feature_he_reviews_takes_his_word() -> None:
    feature = reviewed(full()).task
    part = Part(slug="part-one", ask="the first part", heading="The first part")
    made = part_record.part_task(feature, part, feature.criteria, LATER)
    assert made.owner_review == MOMENT


# ---- the merge rule at each point he can say it ----


def test_said_before_the_proposal_the_proposal_names_him_and_the_text_says_why() -> (
    None
):
    green = with_landing(full(), reviews=(replace(REVIEWED, kind="full"),))
    plain = propose.made(green, world(rules=AGENT), ())
    assert (plain.green, plain.who_acts) == (True, "merger")
    made = propose.made(reviewed(green), world(rules=AGENT), ())
    assert (made.green, made.who_acts) == (True, "owner")
    out = text_of(reviewed(green), rules=AGENT).splitlines()
    assert out[0] == pr_head.GREEN
    assert pr_head.REVIEWS in out
    assert pr_head.REVIEWS not in text_of(green, rules=AGENT).splitlines()


def test_a_careful_change_he_reviews_says_careful_and_his_word_not_the_settings() -> (
    None
):
    called = replace(REVIEWED, careful=True, careful_why="it charges.", kind="full")
    money = Shape(type="feat", why="w", track="full", careful=("money",))
    record = reviewed(with_landing(full(shape=money), reviews=(called,)))
    out = text_of(record, rules=AGENT).splitlines()
    shown = [line for line in out if line.startswith("**Careful**")]
    assert len(shown) == 1
    assert "so the owner merges it" not in shown[0]
    assert "The merge agent may merge it" not in shown[0]
    assert out[out.index(shown[0]) + 1] == pr_head.REVIEWS


def test_said_after_the_proposal_the_merge_agent_may_not_merge_and_the_owner_may() -> (
    None
):
    record = opened()
    world_now = facing(rules=AGENT)
    assert merge.authority(record, world_now) is None
    assert isinstance(
        merge.decide(record, world_now, BY_MERGER, TREE), merge_call.Merging
    )
    said = reviewed(record)
    assert merge.authority(said, world_now) == merge.REVIEWS
    assert code_of(merge.decide(said, world_now, BY_MERGER, TREE)) == "merger-rule"
    assert isinstance(merge.decide(said, world_now, BY_OWNER, TREE), merge_call.Merging)
    due = merge.due(said, world_now)
    assert (due.by, due.why) == ("owner", f"the owner merges it: {merge.REVIEWS}")


def test_said_after_a_careful_change_the_settings_let_the_agent_merge_no_gap_is_his() -> (
    None
):
    gap = replace(READ, verdict="call", gap="the test of criterion 2 is missing")
    record = careful_open(reads=(gap,))
    world_now = facing(rules=AGENT)
    assert merge.due(record, world_now).step == "gap"
    said = reviewed(record)
    assert merge.due(said, world_now).by == "owner"


def look_of(record: Record) -> Look:
    """The board's look at the task, with the settings `land = "agent"` and careful agent."""
    basis = MergeBasis(
        tree=looked.TREE, base=looked.BASE, land="agent", careful="agent"
    )
    return Look(record=record, basis=basis)


def read_merge() -> Record:
    """An open task, green, whose merge agent's read said merge, as the board sees it."""
    found = looked.opened(proposed=looked.proposed(), reads=(looked.read("merge"),))
    return found.record


def test_said_after_a_read_that_said_merge_the_server_merges_nothing_and_he_is_called() -> (
    None
):
    record = read_merge()
    assert merging.merge_wait(look_of(record)) == merging.MERGES
    said = reviewed(record, looked.LATER)
    seen = look_of(said)
    assert merging.merge_wait(seen) == merging.OWNER
    assert merging.owner_reason(seen) == merge.REVIEWS
    assert merge_duty.merger_of(said, forge.Look(), frozenset()) is None
    rows = waiting.rows((seen,), now=looked.LATER)
    assert [(row.kind, row.why) for row in rows] == [
        ("review", merge.REVIEWS),
        ("merge", None),
    ]
    assert where.merge(said, rows[0]).endswith(
        "The owner said he reviews this one before the merge."
    )


def test_said_after_his_approval_it_holds_the_approval_until_he_approves_again() -> (
    None
):
    record = approved(opened())
    assert merge_approval.stands(record).standing is not None
    said = reviewed(record, LATER)
    answer = merge_approval.stands(said)
    assert answer.approval is not None
    assert answer.why == merge_approval_keys.REVIEWS
    assert merge.due(said, facing()).standing is False
    assert merge_duty.merger_of(said, forge.Look(), frozenset()) is None
    landing = said.landing
    assert landing is not None and landing.proposed is not None
    again = merge_approval.granted(landing.proposed, "board", LATER + timedelta(1))
    later = replace(said, landing=replace(landing, standing=again))
    assert merge_approval.stands(later).standing == again


def test_said_before_his_approval_the_approval_stands() -> None:
    said = reviewed(approved(opened()), EARLIER)
    assert merge_approval.stands(said).standing is not None


# ---- one rule, every reader ----


READS = (READ, replace(READ, verdict="call"), replace(READ, verdict=None))
RECORDS = (
    opened(),
    approved(opened()),
    careful_open(),
    opened(reviews=(replace(REVIEWED, counts=Counts(must_fix=1)),)),
)


@pytest.mark.parametrize("record", RECORDS, ids=["green", "approved", "careful", "red"])
@pytest.mark.parametrize("read", READS, ids=["merge", "call", "none"])
@pytest.mark.parametrize("at", [EARLIER, LATER], ids=["before", "after"])
def test_with_his_word_no_reader_gives_the_merge_to_the_merge_agent(
    record: Record, read: object, at: object
) -> None:
    said = reviewed(with_landing(record, reads=(read,)), at)
    world_now: World = facing(rules=AGENT)
    assert merge.authority(said, world_now) == merge.REVIEWS
    assert merge.authority(said, verdict=False) == merge.REVIEWS
    assert merge.who(world_now, (), reviews=True) == "owner"
    assert merge.due(said, world_now).by == "owner"
    seen = Look(record=said, basis=MergeBasis(land="agent", careful="agent"))
    stands = merge_approval.stands(said).standing is not None
    if merging.merge_wait(seen) == merging.MERGES:
        assert stands
    by = merge_duty.merger_of(said, forge.Look(), frozenset())
    assert by in {None, "owner"}
    assert (by == "owner") <= stands


# ---- the board, the task list and the records ----


def test_the_timeline_says_the_merge_waits_for_him_after_his_late_word() -> None:
    record = opened()
    assert moves.waits_for_merge(record)[1] == "The merge agent reads it"
    assert moves.waits_for_merge(reviewed(record))[1] == "It waits for your merge"


def test_a_record_of_lem_0_4_14_with_no_key_reads_as_before_and_keeps_every_key() -> (
    None
):
    old = msgspec.json.encode(opened())
    assert b"owner_review" not in old
    read = msgspec.json.decode(old, type=Record)
    assert read.task.owner_review is None
    assert merge.authority(read, facing()) is None
    written = msgspec.json.decode(msgspec.json.encode(reviewed(read)))
    before = msgspec.json.decode(old)
    assert written["task"] == {**before["task"], "owner_review": "2026-11-25T10:00:00Z"}


def test_the_word_takes_no_new_landing_and_no_careful_review() -> None:
    record = opened(reviews=(replace(REVIEWED, kind="full"),))
    said = log.logged(record, asked=REVIEW, now=MOMENT)
    assert said.landing == record.landing
    assert said.task.owner_careful is None
    assert not careful_words.after_proposal(said)
    assert merge.due(said, facing()).step == "merge"
