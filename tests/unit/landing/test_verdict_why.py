"""The merge agent's reason for its verdict on a moved base (`merge_said.answered`,
`merge_why`, `MergeRead.verdict_why`): the read keeps the sentence of its call on the base in
`why`, where Lem 0.4.25 reads it, and the verdict's reason beside it; a read of Lem 0.4.25 gives
no reason of its verdict, and the merge commit's line and the line of the covered base still give
its base sentence. The cases of criteria 3 and 5, which read no `merge_why`, are in
`test_base_sentence.py`."""

import msgspec
from msgspec.structs import replace

from lem.model.landing import merge_said, merge_why
from lem.records.landing.propose import MergeRead
from unit.landing.test_base_sentence import BASE_LINE, covered_line, squash_body
from unit.landing.verdict_reads import (
    BASE_SAYS,
    BRIEFED,
    CALL,
    CALL_SAYS,
    COMMIT,
    OLD_CALL,
)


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
