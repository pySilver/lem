"""The merge agent's read (`model/landing/mergeread.py`, `merge_said.py`): the verdict and the
call on a moved base from its reply, the read that covers its brief's base by its tree, an answer
that cannot be recorded asked again once and settled the second time (`landing.md` E, "Two
unusable answers", "No answer"), a tip whose read says another round, and the fresh read of
that tip once a passed run of a later round answered it, with two tries in its round."""

from datetime import timedelta
from typing import TYPE_CHECKING

import pytest
from inline_snapshot import snapshot
from msgspec.structs import replace

from lem.app.landing import merge_compared, merge_time
from lem.kernel.errors import Refusal
from lem.model.landing import merge_said, mergeread, phases
from lem.records.journal.proposal import ProposalNoted
from lem.records.landing.propose import MergeDispatch, MergeRead
from lem.records.landing.record import Landing
from unit.landing.merges import MOVED, MOVED_TREE, code_of, facing, moved, opened
from unit.landing.worlds import (
    BASE,
    CHECKED,
    MOMENT,
    OPENED,
    OTHER,
    PROPOSED,
    TIP,
    TREE,
    task,
)

if TYPE_CHECKING:
    from lem.records.approvals import Size
    from lem.records.record import Record

OPENED_LANDING = task("open", **OPENED).landing or Landing()
UNMOVED = mergeread.Briefed(
    tip=TIP, base=BASE, base_tree=TREE, moved=False, by="claude/opus:high"
)
ON_MOVED = replace(UNMOVED, base=MOVED, base_tree=MOVED_TREE, moved=True)


def timed(track: Size, opened: int, *proposals: int) -> Record:
    """A task's opening and each proposal, in minutes from the test's moment."""
    made = task()
    criteria = replace(made.task.criteria, size=track)
    task_at = replace(
        made.task, opened=MOMENT + timedelta(minutes=opened), criteria=criteria
    )
    journal = tuple(
        ProposalNoted(
            at=MOMENT + timedelta(minutes=minute), tip=TIP, green=True, reasons=()
        )
        for minute in proposals
    )
    return replace(made, task=task_at, journal=journal)


def test_the_first_proposal_time_against_the_median_of_the_same_track() -> None:
    first = timed("small", 0, 10, 210)
    second = timed("small", 0, 30)
    full = timed("full", 0, 180)
    current = timed("small", 60, 240, 300)
    later = timed("small", 60, 241)
    records = (first, second, full, current, later)
    measured = merge_time.measured(current, records)
    assert (measured.seconds, measured.expected) == (3 * 3600, 20 * 60)
    assert "the median of 2 earlier tasks of the fast track" in measured.source
    assert merge_time.measured(first, records).expected is None
    assert merge_time.measured(timed("small", 0), records).seconds is None


def test_records_that_do_not_read_are_named_after_the_source_of_the_time() -> None:
    assert merge_compared.left_out(()) == ""
    assert merge_compared.left_out(("broken", "torn")) == (
        "; the records of broken, torn do not read, so the comparison leaves them out"
    )


def first_read(briefed: mergeread.Briefed, reply: str | None) -> MergeRead:
    found = mergeread.decide(task("open", **OPENED), briefed, reply, MOMENT)
    assert isinstance(found, MergeRead), found
    return found


@pytest.mark.parametrize(
    ("reply", "verdict"),
    [
        ("Verdict: merge\n\nOne word; the checks hold.", "merge"),
        ("Verdict: merge.\nBase: safe.", "merge"),
        ("# Verdict: call. The owner reads it.", "call"),
        ("> Verdict: Merge", "merge"),
        ("**Verdict:** call. The owner reads it.", None),
        ("", None),
        ("It looks fine.\nVerdict: merge.", None),
        ("merge", None),
        ("Merge conflicts remain.", None),
        ("Call the owner.", None),
    ],
    ids=[
        "plain",
        "verdict and base",
        "heading",
        "quote",
        "a bold label",
        "empty",
        "verdict below",
        "no label",
        "prose that starts with merge",
        "prose that starts with call",
    ],
)
def test_the_verdict_is_the_first_line(reply: str, verdict: str | None) -> None:
    assert merge_said.verdict_of(reply) == verdict


@pytest.mark.parametrize(
    ("reply", "call"),
    [
        (
            "Verdict: merge.\nBase: safe. Only a document moved.",
            ("safe", "Only a document moved."),
        ),
        (
            "Verdict: merge\nBase: another round, a function it calls was renamed",
            ("another round", "a function it calls was renamed"),
        ),
        ("Verdict: merge\nBase: safe.", None),
        ("Verdict: merge", None),
        ("Verdict: merge\nIt holds.", None),
        ("Verdict: merge\nSafe only after the failing test passes.", None),
    ],
    ids=["safe", "another round", "no why", "no second line", "no call", "no label"],
)
def test_the_call_on_a_moved_base_is_the_second_line_with_its_why(
    reply: str, call: tuple[str, str] | None
) -> None:
    assert merge_said.base_call_of(reply) == call


def test_a_verdict_is_recorded_with_its_sentence_never_the_word_alone() -> None:
    read = first_read(UNMOVED, "Verdict: merge\n\nOne word; the checks hold.\n")
    assert (read.verdict, read.why, read.base, read.base_tree) == (
        "merge",
        "One word; the checks hold.",
        BASE,
        TREE,
    )
    said = first_read(UNMOVED, "Verdict: call. The criterion is not met.")
    assert (said.verdict, said.why) == ("call", "The criterion is not met.")
    bare = first_read(UNMOVED, "Verdict: merge")
    assert (bare.verdict, bare.why) == ("merge", None)


def test_a_read_on_a_moved_base_keeps_its_call_and_why() -> None:
    read = first_read(ON_MOVED, "Verdict: merge.\nBase: safe. Only README.md moved.")
    assert (read.verdict, read.base_call, read.why) == (
        "merge",
        "safe",
        "Only README.md moved.",
    )


@pytest.mark.parametrize(
    ("reply", "why"),
    [
        (
            "***\nVerdict: merge.\nBase: safe. Docs only.",
            "its first line gave no verdict",
        ),
        (
            "Verdict: merge.\n>\nBase: safe. Docs only.",
            "its second line gave no call on the moved base",
        ),
    ],
)
def test_markdown_only_lines_keep_their_place_in_a_moved_base_reply(
    reply: str, why: str
) -> None:
    read = first_read(ON_MOVED, reply)
    assert (read.verdict, read.base_call, read.attempts, read.why) == (
        None,
        None,
        1,
        why,
    )
    assert code_of(mergeread.again(read)) == "no-verdict"


def test_an_answer_that_cannot_be_recorded_is_asked_again_once() -> None:
    first = first_read(UNMOVED, "It looks fine to me.")
    assert (first.verdict, first.attempts) == (None, 1)
    assert first.why == "its first line gave no verdict"
    retry = mergeread.again(first)
    assert isinstance(retry, Refusal)
    assert (retry.code, retry.why, retry.fix) == snapshot(
        (
            "no-verdict",
            "the merge agent's answer was not recorded: its first line gave no verdict; the merge agent is asked again",
            "a fresh merge agent reads the same brief, and its reply is written down with the same --tip, --base and --dispatch",
        )
    )
    assert not mergeread.settled(first)


def test_the_second_unusable_answer_on_an_unmoved_base_calls_the_owner_with_no_verdict() -> (
    None
):
    first = first_read(UNMOVED, "It looks fine to me.")
    record = task("open", **{**OPENED, "reads": (first,)})
    second = mergeread.decide(record, UNMOVED, "Looks good.\nVerdict: merge.", MOMENT)
    assert isinstance(second, MergeRead)
    assert (second.verdict, second.base_call, second.attempts) == (None, None, 2)
    assert second.why is not None
    assert "`Verdict: merge.`" in second.why
    assert mergeread.again(second) is None
    assert mergeread.settled(second)
    landing = replace(OPENED_LANDING, reads=(first, second))
    assert mergeread.latest(landing, facing().base_tree) == second


def test_no_answer_twice_on_an_unmoved_base_says_that_the_last_try_gave_none() -> None:
    first = first_read(UNMOVED, None)
    assert (first.no_answer, first.why) == (True, "it ended with no answer")
    record = task("open", **{**OPENED, "reads": (first,)})
    second = mergeread.decide(record, UNMOVED, None, MOMENT)
    assert isinstance(second, MergeRead)
    assert second.why == (
        "the merge agent twice gave no answer with a verdict on its first line; "
        "its last try ended with no answer"
    )


def test_the_second_unusable_answer_on_a_moved_base_is_another_round_in_lems_words() -> (
    None
):
    first = first_read(ON_MOVED, "Verdict: merge.")
    assert first.why == "its second line gave no call on the moved base"
    record = task("open", **{**OPENED, "reads": (first,)})
    second = mergeread.decide(record, ON_MOVED, None, MOMENT)
    assert isinstance(second, MergeRead)
    assert (second.verdict, second.base_call) == (None, "another round")
    assert second.why == (
        "the merge agent's answer could not be recorded twice (it ended with no answer), "
        "and in doubt the checks run again"
    )
    landing = replace(record.landing, reads=(first, second)) if record.landing else None
    assert landing is not None
    assert mergeread.another_round(landing) == second


def test_unusable_answers_count_for_their_own_tip_and_base_only() -> None:
    other = replace(first_read(UNMOVED, None), base=OTHER)
    record = task("open", **{**OPENED, "reads": (other,)})
    again = mergeread.decide(record, UNMOVED, None, MOMENT)
    assert isinstance(again, MergeRead)
    assert again.attempts == 1


def test_a_reply_of_another_tip_or_with_no_proposal_or_after_another_round_is_refused() -> (
    None
):
    record = task("open", **OPENED)
    old = replace(UNMOVED, tip=OTHER)
    stale = mergeread.decide(record, old, "merge", MOMENT)
    assert isinstance(stale, Refusal)
    assert (stale.code, stale.why, stale.fix) == snapshot(
        (
            "old-tip",
            "the reply is of the brief of 9999999999999999999999999999999999999999, and the proposal is 1111111111111111111111111111111111111111 now: it read an earlier proposal, and it is not written down",
            "lem land merge-review fix-the-login writes the brief of this one, and a fresh merge agent reads it",
        )
    )
    unproposed = mergeread.decide(task("landing"), UNMOVED, "merge", MOMENT)
    assert isinstance(unproposed, Refusal)
    assert (unproposed.code, unproposed.why, unproposed.fix) == snapshot(
        (
            "no-pull",
            "fix-the-login proposes no pull request yet",
            "lem land propose fix-the-login comes first",
        )
    )
    said = replace(
        first_read(ON_MOVED, "Verdict: merge\nBase: another round, it renamed f."),
        tip=TIP,
    )
    after = task("open", **{**OPENED, "reads": (said,)})
    round_due = mergeread.decide(after, UNMOVED, "Verdict: merge", MOMENT)
    assert isinstance(round_due, Refusal)
    assert (round_due.code, round_due.why, round_due.fix) == snapshot(
        (
            "another-round",
            "the merge agent's read of 1111111111111111111111111111111111111111 said that the moved base needs another round of the checks, and no passed run of a later round answers that yet",
            "lem land next fix-the-login names the new round",
        )
    )


def test_a_read_is_usable_for_the_proposed_tip_on_its_base_tree_once_it_settles() -> (
    None
):
    read = first_read(UNMOVED, "Verdict: merge\nIt holds.")
    landing = opened(reads=(read,)).landing
    assert landing is not None
    assert mergeread.latest(landing, facing().base_tree) == read
    assert mergeread.latest(landing, facing(base=MOVED).base_tree) == read
    assert mergeread.latest(landing, moved().base_tree) is None
    older = replace(read, tip=OTHER)
    assert mergeread.latest(replace(landing, reads=(older,)), TREE) is None
    assert mergeread.latest(landing) == read
    assert mergeread.latest(landing, MOVED_TREE) is None


def test_prose_with_no_label_is_an_answer_that_cannot_be_recorded() -> None:
    said = "Merge conflicts remain.\nSafe only after the failing test passes.\n"
    read = first_read(ON_MOVED, said)
    assert (read.verdict, read.base_call) == (None, None)
    assert code_of(mergeread.again(read)) == "no-verdict"


def test_a_safe_call_on_a_base_that_did_not_move_does_not_bind_a_later_merge() -> None:
    note = "Verdict: merge. The checks passed.  \nBase: safe. Nothing moved."
    read = first_read(UNMOVED, note)
    assert (read.verdict, read.base_call, read.why, read.at) == (
        "merge",
        None,
        "The checks passed.",
        MOMENT,
    )


def test_the_explanation_can_quote_the_verdict_label() -> None:
    read = first_read(
        UNMOVED, "Verdict: merge. The duplicate Verdict: call was removed."
    )
    assert read.why == "The duplicate Verdict: call was removed."


def test_a_bold_reason_is_kept_without_the_format_marks() -> None:
    read = first_read(ON_MOVED, "Verdict: merge\n**Base: safe. Only README.md moved.**")
    assert (read.base_call, read.why) == ("safe", "Only README.md moved.")


def test_two_replies_without_a_verdict_tell_the_owner_it_never_appeared() -> None:
    first = first_read(UNMOVED, "It looks fine to me.")
    record = opened(reads=(first,))
    second = mergeread.decide(record, UNMOVED, "The tests pass.", MOMENT)
    assert isinstance(second, MergeRead)
    assert (second.verdict, second.attempts) == (None, 2)
    assert second.why == (
        "the merge agent twice gave no verdict on its first line; "
        "its last answer gives no verdict at all"
    )


def test_a_base_call_keeps_an_explanations_last_word() -> None:
    read = first_read(ON_MOVED, "Verdict: merge\nBase: safe. It only changes Model X")
    assert read.why == "It only changes Model X"


def test_a_task_that_proposed_nothing_has_no_request_for_another_round() -> None:
    assert mergeread.another_round(Landing()) is None


SEAT = "claude/opus:high"


def dispatched(number: int, round_of: int) -> MergeDispatch:
    """The start `number` of the merge agent on the tip and `MOVED`, in round `round_of`."""
    return MergeDispatch(
        number=number,
        tip=TIP,
        base=MOVED,
        round=round_of,
        seat=SEAT,
        brief=f"merge-brief-{number}.md",
        at=MOMENT,
    )


# The read of the tip on `MOVED` in round 1 that says another round, answered by the passed run
# of the tip on `MOVED` in round 2, which holds the base: the tip proposed on `MOVED` again.
ROUND_READ = MergeRead(
    tip=TIP,
    base=MOVED,
    base_tree=MOVED_TREE,
    verdict="merge",
    base_call="another round",
    why="a function it calls was renamed",
    dispatch=1,
    at=MOMENT,
)
ANSWERED = opened(
    round=2,
    checked=replace(CHECKED, base=MOVED, base_tree=MOVED_TREE, round=2, at=MOMENT),
    proposed=replace(PROPOSED, base=MOVED),
    reads=(ROUND_READ,),
    dispatches=(dispatched(1, 1), dispatched(2, 2)),
)
# The fresh merge agent's brief of the tip on `MOVED`: the checks ran there, so it did not move.
FRESH = mergeread.Briefed(
    tip=TIP,
    base=MOVED,
    base_tree=MOVED_TREE,
    moved=False,
    by=SEAT,
    brief="merge-brief-2.md",
    dispatch=2,
)


def fresh_read(record: Record, reply: str | None) -> tuple[MergeRead, Record]:
    """The fresh merge agent's read of `reply`, and the record with it."""
    read = mergeread.decide(record, FRESH, reply, MOMENT)
    assert isinstance(read, MergeRead), read
    landing = record.landing or Landing()
    return read, replace(record, landing=replace(landing, reads=(*landing.reads, read)))


@pytest.mark.parametrize(
    ("reply", "verdict", "by"),
    [
        ("Verdict: merge.\nBase: another round. It renamed f.", "merge", "merger"),
        ("Verdict: call. The criterion is not met.", "call", "owner"),
    ],
    ids=["merge with a call on the base", "call"],
)
def test_a_fresh_read_of_the_tip_on_the_base_its_round_ran_on_decides_as_any_read(
    reply: str, verdict: str, by: str
) -> None:
    assert ANSWERED.landing is not None
    assert mergeread.another_round(ANSWERED.landing) is None
    assert mergeread.latest(ANSWERED.landing, MOVED_TREE) is None
    assert mergeread.latest(ANSWERED.landing) == ROUND_READ
    seen = moved()
    assert phases.due(ANSWERED, seen).step == "merge-review"
    read, record = fresh_read(ANSWERED, reply)
    assert (read.verdict, read.base_call, read.base, read.dispatch) == (
        verdict,
        None,
        MOVED,
        2,
    )
    assert record.landing is not None
    assert mergeread.latest(record.landing, MOVED_TREE) == read
    due = phases.due(record, seen)
    assert (due.step, due.by) == ("merge", by), due


def test_after_one_unusable_answer_and_the_owners_careful_word_a_fresh_agent_has_two_tries() -> (
    None
):
    unusable = MergeRead(
        tip=TIP,
        base=MOVED,
        base_tree=MOVED_TREE,
        why="its first line gave no verdict",
        dispatch=1,
        at=MOMENT,
    )
    careful = opened(
        round=2,
        proposed=replace(PROPOSED, owner_careful=True),
        reads=(unusable,),
        dispatches=(dispatched(1, 1), dispatched(2, 2)),
    )
    word = replace(careful, task=replace(careful.task, owner_careful=MOMENT))
    first, record = fresh_read(word, "It looks fine to me.")
    assert (first.attempts, mergeread.settled(first)) == (1, False)
    assert code_of(mergeread.again(first)) == "no-verdict"
    second, _ = fresh_read(record, "It still looks fine.")
    assert (second.verdict, second.attempts, mergeread.settled(second)) == (
        None,
        2,
        True,
    )
