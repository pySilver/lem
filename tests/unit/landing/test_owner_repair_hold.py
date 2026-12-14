"""The hold of the tip the owner asked to repair at the merge, its end with no commit, and the
records of the release before (criteria 3, 5 and 9 of
`docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md`, task 1).

While his newest repair of the proposed tip has not ended, that tip merges by no route: the merge
agent's read that says merge clears no place in the merge line and its merge is refused
(`merge_authority.authority`, outside its `verdict` gate; `front_authority.cleared`), his approval
of that tip does not stand (`merge_approval.stands`) for the line, the server's merge or the run
of the front (`merge_front.resumes`), and the task's session waits for the repair
(`model/landing/owner_repair.py`), and no new round of that tip starts until its builder
committed. A repair whose builder ended with no commit holds nothing, and the merge of that tip is
then his, whatever `branch.land` says now (decision 13 of the task).

The tip is `TIP` (`a1b2c3d`), proposed, and the merge agent's read of it says merge: the merge
was his by his own `branch.land`, which says `agent` again now (the plan talk, question 10), so
that with no repair the merge agent merges it."""

from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from lem.board.views import telling
from lem.board.views.panel import heads
from lem.board.views.standing import Standing
from lem.board.views.world import Seen
from lem.model.landing import (
    front_authority,
    merge,
    merge_approval,
    merge_call,
    merge_front,
    phases,
    start,
)
from lem.model.landing.merge_asked import Asked
from lem.model.owner import merges, merging
from lem.model.owner.looks import Look, MergeBasis
from lem.records.journal.landing import CheckWait, MergeWait
from lem.records.landing.start import Started
from lem.records.record import Record
from unit.landing.front_line import GIFT, cleared
from unit.landing.merges import (
    BY_MERGER,
    BY_OWNER,
    SUBJECT,
    code_of,
    facing,
    moved,
    opened,
)
from unit.landing.owner_repairs import REPAIRED, at, building, repair, repaired
from unit.landing.test_review_stop_front import approved
from unit.landing.worlds import BASE, READ, SEEN, TREE

if TYPE_CHECKING:
    from collections.abc import Callable

# The merge agent's read that calls the owner on the proposed tip.
CALL = replace(READ, verdict="call")
# The server's merge in his name of his approval that stands.
STANDING = Asked(by="owner", via="server", standing=True, subject=SUBJECT)
# The merge agent read the tip at 11:00; he answered its merge call with Repair at 11:30.
READ_AT = at(11)
ASKED = at(11, 30)
# The tip a clean rebase onto a base that moved makes of the tip he asked to repair.
REBASED = "6" * 40
# His repair as it runs: waiting for what it should change, or its builder at work.
RUNNING: dict[str, Callable[[Record], Record]] = {
    "the question of what to repair waits": lambda record: repaired(
        record, repair(ASKED, what=None)
    ),
    "its builder works": lambda record: building(
        repaired(record, repair(ASKED)), ASKED
    ),
}


def look_at(record: Record) -> Look:
    """The board's look at `record`, with origin's base as the checks saw it and `branch.land`
    at `agent`."""
    return Look(record=record, basis=MergeBasis(tree=TREE, base=BASE, land="agent"))


@pytest.mark.parametrize("state", RUNNING)
def test_while_his_repair_runs_the_merge_agents_read_merges_nothing(state: str) -> None:
    read_says_merge = cleared(GIFT, READ_AT)
    # with no repair, the read holds the task's place in the line, and the merge agent merges
    assert front_authority.cleared(read_says_merge, "agent") == READ_AT
    record = RUNNING[state](read_says_merge)
    assert merge.authority(record, facing(), verdict=False) is not None
    assert front_authority.cleared(record, "agent") is None
    assert code_of(merge.decide(record, facing(), BY_MERGER, TREE)) == "merger-rule"
    assert merge_front.resumes(record, moved(front=GIFT)) is None
    assert phases.due(record, facing()).step == "wait"


@pytest.mark.parametrize("state", RUNNING)
def test_while_his_repair_runs_his_approval_of_the_tip_does_not_stand(
    state: str,
) -> None:
    given = approved(opened(), at(10))
    slug = given.task.slug
    # with no repair, his approval stands, and the server merges it
    assert merge_approval.stands(given).standing is not None
    assert isinstance(merge.decide(given, facing(), STANDING, TREE), merge_call.Merging)
    record = RUNNING[state](given)
    answer = merge_approval.stands(record)
    assert (answer.standing, answer.why is not None) == (None, True)
    assert front_authority.of(record, "agent") is None
    assert code_of(merge.decide(record, facing(), STANDING, TREE)) == "tip"
    assert merge_front.resumes(record, moved(front=slug)) is None


@pytest.mark.parametrize("state", RUNNING)
def test_while_his_repair_runs_his_own_merge_word_merges_nothing_and_no_merge_waits(
    state: str,
) -> None:
    """Criterion 3 on a read that calls him: his own merge word of the tip he asked to
    repair is refused (decision 14 of the task), and no merge of that tip waits for him in
    "Waits for you" or in his Inbox; the one row, while his repair waits for its words, is
    the question of what to repair."""
    called = opened(reads=(replace(READ, at=READ_AT, verdict="call"),))
    # with no repair, his merge waits for him, and his word merges the tip
    assert [row.kind for row in merges.merge_rows(look_at(called))].count("merge") == 1
    assert isinstance(
        merge.decide(called, facing(), BY_OWNER, TREE), merge_call.Merging
    )
    record = RUNNING[state](called)
    assert code_of(merge.decide(record, facing(), BY_OWNER, TREE)) == "repair"
    rows = merges.merge_rows(look_at(record))
    slug = record.task.slug
    assert [row for row in rows if row.key != f"repair:{slug}"] == []


@pytest.mark.parametrize("state", RUNNING)
def test_while_his_repair_runs_a_merge_wait_from_before_it_hides_it_nowhere(
    state: str,
) -> None:
    """Criterion 3 after a merge of his under another task's merge lock (review 2, must-fix
    1): at 11:15 his merge of the tip waited for the merge of `other-task`, and the merge was
    refused with nothing kept; at 11:30 he answered with Repair. The card and the panel's head
    say his repair, not that old wait; a wait of the checks after the repair's moment still
    shows."""
    stale = MergeWait(at=at(11, 15), behind="other-task")
    called = opened(reads=(replace(READ, at=READ_AT, verdict="call"),))
    called = replace(called, journal=(*called.journal, stale))
    # with no repair, the card says the wait for the other task's merge
    assert telling.waiting(called) is not None
    record = RUNNING[state](called)
    asks = state == "the question of what to repair waits"
    standing = Standing(
        column="checks", look="lem", who="", label="Open", icon="", since=ASKED
    )
    expected = telling.ASKS if asks else telling.REPAIRS
    assert telling.line(record, standing, "Checks") == expected
    head = heads.REPAIR_ASKS if asks else heads.REPAIR
    assert heads.status_head(Seen(record=record), ()) == head
    checks = CheckWait(at=at(12), reason="behind", behind="other-task", why="first")
    later = replace(record, journal=(*record.journal, checks))
    assert telling.line(later, standing, "Checks") == telling.checks_wait(checks)


@pytest.mark.parametrize("state", RUNNING)
def test_while_his_repair_runs_with_no_commit_no_new_round_of_its_tip_starts(
    state: str,
) -> None:
    """Criterion 5 on a base that moved: while his repair of the proposed tip runs and its
    builder committed nothing, a pull request that GitHub shows behind its base, or one that
    GitHub calls conflicting, starts no round of that tip, which would rebase it and leave the
    repair out; the due step is the repair's own, which its end with no commit takes. Once the
    builder committed, the round of the new tip starts."""
    behind = facing(pull=replace(SEEN, behind=True), base_in_tip=False)
    called = opened(reads=(replace(READ, at=READ_AT, verdict="call"),))
    # with no repair, the pull request behind its base gets a new round
    assert phases.due(called, behind).step == "start"
    record = RUNNING[state](called)
    found = phases.due(record, behind)
    assert found.step == "wait", found
    # the step is the repair's own; the module comes with the change, so the case imports it
    # only after the assertion that the code before the change fails
    from lem.model.landing import owner_repair

    assert found == owner_repair.session_step(record)
    for conflicting in (False, True):
        refused = start.decide(record, behind, start.Facts(), conflicting=conflicting)
        assert code_of(refused) == "repair"
    committed = replace(behind, tip=REPAIRED)
    assert phases.due(record, committed).step == "start"
    begun = start.decide(record, committed, start.Facts(), conflicting=False)
    assert isinstance(begun, Started), begun


def test_a_repair_that_ended_with_no_commit_gives_the_merge_of_its_tip_to_him() -> None:
    """Criterion 5: the builder of his repair committed nothing, so the hold ends and the
    merge of the tip is his again, also with `branch.land` at `agent` and a read that says
    merge; no round runs, and his new Merge of that tip takes effect."""
    record = repaired(cleared(GIFT, READ_AT), repair(ASKED, ended=at(12)))
    assert merge.authority(record, facing(), verdict=False) is not None
    assert front_authority.cleared(record, "agent") is None
    found = phases.due(record, facing())
    assert (found.step, found.by) == ("merge", "owner")
    assert merging.merge_wait(look_at(record)) == merging.OWNER
    merged = approved(record, at(13))
    assert merge_approval.stands(merged).standing is not None
    assert isinstance(
        merge.decide(merged, facing(), STANDING, TREE), merge_call.Merging
    )


def test_his_approval_before_a_repair_with_no_commit_moves_to_no_rebased_tip() -> None:
    """Criterion 5 after a base that moved: he approved the merge of the tip at 10:00 while
    another task held the front of the merge line, answered its merge call with Repair at
    11:30, and the builder committed nothing at 12:00; the round of the moved base rebases
    the tip cleanly, and at its proposal his approval from before the repair moves to no new
    tip, so that the server merges nothing in his name and his merge question goes again. An
    approval he gave after that end moves as any other."""
    given = approved(opened(), at(10))
    landing = given.landing
    assert landing is not None
    assert landing.proposed is not None
    rebased = replace(landing.proposed, tip=REBASED, at=at(13))
    # with no repair, the clean rebase carries his approval to the new tip
    carried = merge_approval.moved(landing, rebased, carried=True)
    assert carried is not None
    assert carried.tip == REBASED
    ended = repaired(given, repair(ASKED, ended=at(12))).landing
    assert ended is not None
    assert merge_approval.moved(ended, rebased, carried=True) is None
    judged = merge_approval.judged(ended, rebased, carried=True)
    assert judged is not None
    assert judged.state == "ended"
    again = approved(repaired(given, repair(ASKED, ended=at(12))), at(12, 30)).landing
    assert again is not None
    assert merge_approval.moved(again, rebased, carried=True) is not None


def test_a_record_of_the_release_before_takes_its_steps_and_keeps_its_keys() -> None:
    """Criterion 9, in the form of the two-release rule of AGENTS.md: an open landing at his
    merge wait on the tip, the merge agent's read of it calling him, written with no key
    `repairs` (the form of Lem 0.4.33), reads here with the same due step and the same wait,
    his merge of the tip and no step of a repair; and the record this release writes from it
    with his repair holds each key of that form with its value, and the repair beside them."""
    old = opened(reads=(CALL,))
    raw = msgspec.json.decode(msgspec.json.encode(old), type=dict[str, object])
    before = raw["landing"]
    assert isinstance(before, dict)
    assert "repairs" not in before
    read = msgspec.json.decode(msgspec.json.encode(raw), type=Record)
    found = phases.due(read, facing())
    assert (found.step, found.by) == ("merge", "owner")
    assert merging.merge_wait(look_at(read)) == merging.OWNER
    kept = repair(ASKED)
    written = msgspec.json.encode(repaired(read, kept))
    landing = msgspec.json.decode(written, type=dict[str, object])["landing"]
    assert isinstance(landing, dict)
    assert {key: landing.get(key) for key in before} == before
    assert landing.get("repairs") == [msgspec.to_builtins(kept)]
