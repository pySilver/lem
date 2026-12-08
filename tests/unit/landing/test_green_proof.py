"""The reviewer's verdict on the proof of the criteria as a reason of green
(`model/landing/green_proof.py`): a "yes" is green, a "no" and a test with no verdict are not,
the verdict is bound to the evidence the reviewer read, a "no" gives the review's sentence and
the test's command, and the records of the release before are read."""

import msgspec
from msgspec.structs import replace

from lem.model.landing import green, green_proof, propose
from lem.model.landing.review_said import Judged, Said
from lem.records.landing.review import Reviewed
from lem.records.red import Inputs, Proved, Red, RedTest, WithoutTest
from unit.landing.proposals import full, with_landing
from unit.landing.worlds import BASE, MOMENT, REVIEWED, TIP, world

# The test of criterion 1 as its run kept it, with the file of its words on the base.
RAN = RedTest(
    criterion=1,
    command="sh tests/check.sh",
    files=("tests/check.sh",),
    on_branch=0,
    on_base=1,
    base_output="red/criterion-1.1-base.log",
)
RED = Red(
    ok=True,
    at=MOMENT,
    digest="d1",
    inputs=Inputs(tip=TIP, base=BASE),
    tests=(RAN,),
    without_a_test=(WithoutTest(criterion=2, why="the suite holds it"),),
)
YES = Proved(
    evidence=green_proof.evidence(RAN),
    shows=True,
    why="its assertion that the date stays on one line fails",
)
HELPER = "the run stopped before the test: tests/helpers.sh is not on the base"
NO = replace(YES, shows=False, why=HELPER)
FOR_HELPER = f"criterion 1: no proof, {HELPER} (`sh tests/check.sh`)"
UNJUDGED = (
    "criterion 1: no review said whether its test `sh tests/check.sh` failed on the base "
    "because the change is absent"
)


def proved(red: Red | None, *reviews: Reviewed) -> tuple[str, ...]:
    """The reasons the standard track's green task is not green with the run `red` on record
    and the review attempts `reviews`."""
    made = full()
    criteria = replace(made.task.criteria, red=red)
    record = replace(made, task=replace(made.task, criteria=criteria))
    return green.reasons(with_landing(record, reviews=reviews), ())


def said(*verdicts: Proved) -> Reviewed:
    """An answered review with the verdicts `verdicts` on the proof."""
    return replace(REVIEWED, proof=verdicts)


def test_a_test_the_review_says_failed_for_the_change_s_absence_is_green() -> None:
    # criterion 2 has no test, so nothing is asked of it
    assert proved(RED, said(YES)) == ()
    assert proved(None, said()) == ()


def test_a_no_is_a_reason_against_green_in_the_review_s_words() -> None:
    assert proved(RED, said(NO)) == (FOR_HELPER,)
    made = full()
    criteria = replace(made.task.criteria, red=RED)
    record = with_landing(
        replace(made, task=replace(made.task, criteria=criteria)), reviews=(said(NO),)
    )
    [reason] = green.found(record, ())
    assert (reason.key.kind, reason.key.subject) == ("base-failure", "1")
    # the pull request and the board read it from the proposal, as each other reason
    made = propose.made(record, world(), ())
    assert not made.green
    assert reason.text in made.reasons
    assert reason.key in (made.reason_keys or ())


def test_a_test_with_no_verdict_and_a_review_of_the_release_before_are_not_green() -> (
    None
):
    # a review of Lem 0.4.16 gave no verdict on the proof: unknown, not green
    assert proved(RED, said()) == (UNJUDGED,)
    other = RedTest(criterion=1, command="sh tests/other.sh", on_base=1)
    assert proved(RED, said(replace(YES, evidence=green_proof.evidence(other)))) == (
        UNJUDGED,
    )
    # no review answered yet
    assert proved(RED) == ("no review read the change", UNJUDGED)


def test_a_proof_that_ran_again_with_another_line_or_exit_drops_the_verdict() -> None:
    for moved in (
        replace(RAN, on_base=2),
        replace(RAN, command="sh tests/check.sh -v"),
        replace(RAN, files=("tests/check.sh", "tests/helpers.sh")),
        replace(RAN, criterion=3),
    ):
        [reason] = proved(replace(RED, tests=(moved,)), said(YES))
        assert "no review said whether its test" in reason


def test_the_same_line_under_two_criteria_has_two_verdicts() -> None:
    # full-run-takes-each-level-workers (2026-12-02): one command under criteria 1 and 2
    shared = replace(RAN, criterion=2)
    assert green_proof.evidence(shared) != green_proof.evidence(RAN)
    both = replace(RED, tests=(RAN, shared))
    assert proved(both, said(YES)) == (UNJUDGED.replace("criterion 1", "criterion 2"),)
    two = replace(YES, evidence=green_proof.evidence(shared))
    assert proved(both, said(YES, two)) == ()


def test_the_same_line_two_times_under_one_criterion_takes_one_verdict() -> None:
    twice = replace(
        RED, tests=(RAN, replace(RAN, base_output="red/criterion-1.2-base.log"))
    )
    assert proved(twice, said(YES)) == ()
    assert proved(twice, said(NO)) == (FOR_HELPER,)
    assert proved(twice, said()) == (UNJUDGED,)
    made = full()
    criteria = replace(made.task.criteria, red=twice)
    record = replace(made, task=replace(made.task, criteria=criteria))
    answer = Said(
        attempt=1,
        tip=TIP,
        kind="read",
        answered=("claude",),
        proof=(Judged(evidence=YES.evidence, shows=True, why=YES.why),),
    )
    assert green_proof.refused(answer, record) is None
    two = replace(answer, proof=answer.proof * 2)
    refusal = green_proof.refused(two, record)
    assert refusal is not None
    assert refusal.why == (
        "the record gives no single verdict on the test of criterion 1, `sh tests/check.sh`"
    )


def test_a_run_with_the_same_evidence_keeps_the_verdict_of_the_newest_answered_review() -> (
    None
):
    # another run at another moment, with the same command, files and exit: a clean rebase,
    # or a run on the same tip that replaced the proof; its words differ, and the file that
    # keeps them is no part of the evidence, from a run of the release before too
    again = replace(RED, at=MOMENT.replace(hour=1), inputs=Inputs(tip=TIP, base=TIP))
    assert proved(again, said(YES)) == ()
    for kept in ("red/criterion-1.1-base.log", None):
        words = replace(RED, tests=(replace(RAN, base_output=kept),))
        assert proved(words, said(YES)) == ()
    # a silent attempt after it does not drop it; a newer answered review decides
    silent = replace(REVIEWED, attempt=2, answered=(), proof=())
    reasons = proved(RED, said(YES), silent)
    assert UNJUDGED not in reasons
    assert proved(RED, said(YES), replace(said(NO), attempt=2)) == (FOR_HELPER,)


def test_the_records_of_the_release_before_are_read_and_the_new_keep_each_old_key() -> (
    None
):
    old_test = {
        "criterion": 1,
        "command": "sh tests/check.sh",
        "files": ["tests/check.sh"],
        "on_branch": 0,
        "on_base": 1,
    }
    assert msgspec.json.decode(msgspec.json.encode(old_test), type=RedTest) == replace(
        RAN, base_output=None
    )
    written = msgspec.json.decode(msgspec.json.encode(RAN))
    assert {**old_test, "base_output": RAN.base_output} == written
    old_review = msgspec.json.decode(msgspec.json.encode(REVIEWED))
    assert "proof" not in old_review
    read = msgspec.json.decode(msgspec.json.encode(old_review), type=Reviewed)
    assert read.proof == ()
    new_review = msgspec.json.decode(msgspec.json.encode(said(YES)))
    assert {key: new_review[key] for key in old_review} == old_review
    assert new_review["proof"] == [
        {"evidence": YES.evidence, "shows": True, "why": YES.why}
    ]


def test_a_test_skipped_on_the_branch_is_no_proof_in_the_review_s_words() -> None:
    # criterion 2's test printed `1 failed` on the base and `1 skipped` on the branch; the
    # review read both files and said no
    skipped = replace(
        RAN,
        criterion=2,
        base_output="red/criterion-2.1-base.log",
        branch_output="red/criterion-2.1-branch.log",
    )
    run = replace(RED, tests=(skipped,), without_a_test=())
    why = "the test was skipped on the branch."
    no = Proved(evidence=green_proof.evidence(skipped), shows=False, why=why)
    [text] = proved(run, said(no))
    assert text == (
        "criterion 2: no proof, the test was skipped on the branch (`sh tests/check.sh`)"
    )
    assert "failed" not in text
    made = full()
    criteria = replace(made.task.criteria, red=run)
    record = with_landing(
        replace(made, task=replace(made.task, criteria=criteria)), reviews=(said(no),)
    )
    proposal = propose.made(record, world(), ())
    assert not proposal.green
    assert text in proposal.reasons


def test_a_verdict_on_a_run_that_kept_no_branch_output_binds_no_run_that_keeps_one() -> (
    None
):
    # a review of the release before said yes on RAN, whose run kept no branch output; the run
    # after the update keeps one, with the same criterion, command, files and exit
    heard = replace(RAN, branch_output="red/criterion-1.1-branch.log")
    assert green_proof.evidence(heard) != green_proof.evidence(RAN)
    assert proved(replace(RED, tests=(heard,)), said(YES)) == (UNJUDGED,)
    again = replace(YES, evidence=green_proof.evidence(heard))
    assert proved(replace(RED, tests=(heard,)), said(again)) == ()
