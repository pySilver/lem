"""The sentence of the merge agent's call on a moved base stays where it is read (criteria 3 and
5 of `docs/plans/2026-12-07-merge-question-gives-the-verdict-reason.md`): the merge commit's line
and the line of the covered base give it for a read of this release, and for that read decoded by
the struct of Lem 0.4.25 (the rule of two releases, `AGENTS.md`). Nothing here reads `merge_why`
or another module of that change, so the file starts on the base commit too, and its cases fail
there at their own assertions."""

from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.model.landing import merge, merge_call, merge_lines, merge_said, reconcile
from lem.model.landing.reconcile import Trees
from lem.records.landing.merge import Merged
from unit.landing.merges import BY_MERGER, DONE, MOVED_TREE, facing, moved, opened
from unit.landing.verdict_reads import (
    BASE_SAYS,
    BRIEFED,
    CALL,
    CALL_SAYS,
    MERGE,
    MERGE_SAYS,
    MOVED,
    OldMergeRead,
    as_lem_0_4_25,
)
from unit.landing.worlds import BASE, READ, TREE

if TYPE_CHECKING:
    from lem.records.landing.propose import MergeRead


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
