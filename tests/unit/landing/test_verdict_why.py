"""The merge agent's reason for its verdict on a moved base (`merge_said.answered`,
`merge_why`, `MergeRead.verdict_why`): the read keeps the sentence of its call on the base in
`why`, where Lem 0.4.25 reads it, and the verdict's reason beside it; the merge commit's line and
the line of the covered base give the base sentence for a read of either form, and for a new read
decoded by the struct of Lem 0.4.25 (the rule of two releases, `AGENTS.md`)."""

from typing import Literal

import msgspec
from msgspec.structs import replace

from lem.model.landing import (
    merge,
    merge_call,
    merge_lines,
    merge_said,
    merge_why,
    reconcile,
)
from lem.model.landing.reconcile import Trees
from lem.records.base import Frozen, Moment, Sha, TaskPath
from lem.records.landing.merge import Merged
from lem.records.landing.propose import MergeRead
from unit.landing.merges import BY_MERGER, DONE, MOVED_TREE, facing, moved, opened
from unit.landing.worlds import BASE, MOMENT, READ, TIP, TREE

# origin's main after the checks: commit 924d6c075, which touches only the wake duties.
MOVED = "924d6c075" + "0" * 31
BASE_SAYS = "The one commit that moved touches only the wake duties."
CALL_SAYS = "The request is not green, so the merge is yours."
MERGE_SAYS = "The checks and the review cover the change."
COMMIT = "- 924d6c075 fix(board): the wake duties: only the board's timers moved"
# The merge agent's answer of criterion 1, with the commit that moved after its base line.
CALL = f"Verdict: call. {CALL_SAYS}\nBase: safe. {BASE_SAYS}\n{COMMIT}"
MERGE = f"Verdict: merge. {MERGE_SAYS}\nBase: safe. {BASE_SAYS}"
BRIEFED = MergeRead(tip=TIP, base=MOVED, base_tree=MOVED_TREE, at=MOMENT)
# The read of the call of criterion 1 as Lem 0.4.25 wrote it: the base sentence in `why`.
OLD_CALL = {
    "tip": TIP,
    "base": MOVED,
    "base_tree": MOVED_TREE,
    "verdict": "call",
    "base_call": "safe",
    "why": BASE_SAYS,
    "at": "2026-12-07T01:12:00Z",
}


class OldMergeRead(Frozen, frozen=True, kw_only=True):
    """`MergeRead` as Lem 0.4.25 declares it: the same fields, without `verdict_why`."""

    tip: Sha
    base: Sha
    base_tree: Sha
    verdict: Literal["merge", "call"] | None = None
    base_call: Literal["safe", "another round"] | None = None
    why: str | None = None
    carried_from: Sha | None = None
    attempts: int = 1
    no_answer: bool = False
    by: str | None = None
    brief: TaskPath | None = None
    dispatch: int | None = None
    gap: str | None = None
    review: TaskPath | None = None
    owner_careful: bool = False
    at: Moment


def as_lem_0_4_25(read: MergeRead) -> MergeRead:
    """`read` as Lem 0.4.25 holds it after it decoded the record: each key it knows, and none
    of this release's; `merge_call.moved_line`, `reconcile_coverage.on_other_tree` and
    `merge_lines` are the same code in both releases."""
    old = msgspec.json.decode(msgspec.json.encode(read), type=OldMergeRead)
    return msgspec.json.decode(msgspec.json.encode(old), type=MergeRead)


def squash_body(read: MergeRead) -> str:
    """The body of the merge commit of the merge agent's merge on `MOVED`, on the safe `read`
    that says merge."""
    made = merge.decide(opened(reads=(READ, read)), moved(base=MOVED), BY_MERGER, TREE)
    assert isinstance(made, merge_call.Merging), made
    return made.body


def covered_line(read: MergeRead) -> str | None:
    """The line of the owner's merge on GitHub onto `MOVED`, which the safe `read` covered."""
    trees = Trees(checks=TREE, parent=MOVED_TREE)
    record = opened(reads=(read,))
    seen = facing(base=MOVED, base_tree=MOVED_TREE)
    onto = replace(DONE, base_parent=MOVED)
    found = reconcile.landed(record, seen, onto, ("merger", "server", trees))
    assert isinstance(found, Merged), found
    assert (found.by, found.via) == ("owner", "github")
    assert record.landing is not None
    line, uncovered = reconcile.line_of(record.landing, found, trees, "main")
    assert not uncovered
    return line


BASE_LINE = merge_lines.base_line("main", (BASE, MOVED), BASE_SAYS)


def test_a_call_on_a_moved_base_keeps_the_base_sentence_and_the_verdicts_reason_beside_it() -> (
    None
):
    read = merge_said.answered(BRIEFED, CALL, moved=True)
    assert (read.verdict, read.base_call, read.why, read.verdict_why) == (
        "call",
        "safe",
        BASE_SAYS,
        CALL_SAYS,
    )
    assert merge_why.verdict_why(read, (read,)) == CALL_SAYS
    assert merge_why.base_why(read) == BASE_SAYS


def test_a_bare_verdict_on_a_moved_base_takes_no_commit_that_moved_as_its_reason() -> (
    None
):
    read = merge_said.answered(
        BRIEFED, f"Verdict: call.\nBase: safe. {BASE_SAYS}\n{COMMIT}", moved=True
    )
    assert (read.why, read.verdict_why) == (BASE_SAYS, None)
    assert merge_why.verdict_why(read, (read,)) is None
    assert merge_why.base_why(read) == BASE_SAYS


def test_an_answer_on_a_base_that_did_not_move_is_read_as_before() -> None:
    read = merge_said.answered(
        BRIEFED, "Verdict: call. The criterion is not met.", moved=False
    )
    assert (read.base_call, read.why, read.verdict_why) == (
        None,
        "The criterion is not met.",
        None,
    )
    assert merge_why.verdict_why(read, (read,)) == "The criterion is not met."
    assert merge_why.base_why(read) is None
    below = merge_said.answered(
        BRIEFED, "Verdict: merge\nThe checks hold.", moved=False
    )
    assert (below.why, below.verdict_why) == ("The checks hold.", None)


def test_another_round_that_lem_wrote_gives_no_reason_of_the_merge_agent() -> None:
    first = merge_said.unrecorded(
        BRIEFED, (None, "it ended with no answer"), count=1, moved=True
    )
    assert (first.base_call, first.verdict_why) == (None, None)
    said = (None, "it ended with no answer")
    second = merge_said.unrecorded(BRIEFED, said, count=merge_said.TRIES, moved=True)
    assert second.base_call == "another round"
    assert second.why is not None
    assert second.why.startswith(merge_said.UNRECORDED)
    assert second.verdict_why is None
    assert merge_why.verdict_why(second, (second,)) is None
    assert merge_why.base_why(second) == second.why


def test_the_merge_commit_and_the_covered_base_give_the_base_sentence_of_a_new_read() -> (
    None
):
    # Criterion 3: the merge agent's merge of a safe read that says merge, and the owner's
    # merge on GitHub of the call of criterion 1, each on 924d6c075.
    merged = merge_said.answered(BRIEFED, MERGE, moved=True)
    assert merged.verdict_why == MERGE_SAYS
    body = squash_body(merged)
    assert "924d6c075" in BASE_LINE
    assert BASE_LINE in body
    assert MERGE_SAYS not in body
    called = merge_said.answered(BRIEFED, CALL, moved=True)
    assert called.verdict_why == CALL_SAYS
    assert covered_line(called) == BASE_LINE


def test_a_read_of_lem_0_4_25_on_a_moved_base_keeps_its_base_sentence_and_gives_no_reason() -> (
    None
):
    # Criterion 4, step 3: the read of the call of export-notes that Lem 0.4.25 recorded.
    read = msgspec.json.decode(msgspec.json.encode(OLD_CALL), type=MergeRead)
    assert (read.why, read.verdict_why) == (BASE_SAYS, None)
    assert merge_why.verdict_why(read, (read,)) is None
    assert merge_why.base_why(read) == BASE_SAYS
    assert covered_line(read) == BASE_LINE
    assert BASE_LINE in squash_body(replace(read, verdict="merge"))
    written = msgspec.json.decode(msgspec.json.encode(read))
    assert written == OLD_CALL


def test_a_new_read_keeps_the_base_sentence_where_lem_0_4_25_reads_it() -> None:
    # Criterion 5: the owner goes back to Lem 0.4.25 while the merge of export-notes waits.
    called = merge_said.answered(BRIEFED, CALL, moved=True)
    written = msgspec.json.decode(msgspec.json.encode(called))
    old = msgspec.json.decode(msgspec.json.encode(called), type=OldMergeRead)
    kept = msgspec.json.decode(msgspec.json.encode(old))
    assert written == {**kept, "verdict_why": CALL_SAYS}
    assert old.why == BASE_SAYS
    assert covered_line(as_lem_0_4_25(called)) == BASE_LINE
    merged = merge_said.answered(BRIEFED, MERGE, moved=True)
    body = squash_body(as_lem_0_4_25(merged))
    assert BASE_LINE in body
    assert MERGE_SAYS not in body
