"""The proof of the criteria: rows C016 (with its input X013), C017, C019, C020 and C021 of the
merged list of the new suite. Each case reads the keys of what the code gives (a refusal's code,
a flag, a reason's kind and subject, a file of the record), never its words. A verdict binds the
output its test printed, and keeps the key the release before reads (criteria 1 and 4 of the
task skipped-test-voids-review)."""

from datetime import timedelta
from typing import TYPE_CHECKING, NamedTuple
from unittest.mock import Mock

import msgspec
import pytest
from msgspec.structs import replace

from lem.app.landing import (
    checks_criteria,
    checks_git,
    checks_judge,
    checks_red_places,
    checks_red_run,
    frame,
)
from lem.app.tasks import bases
from lem.kernel import files
from lem.kernel.errors import Refusal
from lem.model.landing import checks_red, green, green_proof, review, review_due
from lem.model.landing.review_said import Judged, Named, Said
from lem.model.landing.world import Due, Held
from lem.records.criterion import Criterion
from lem.records.landing.record import Landing
from lem.records.landing.review import Reviewed
from lem.records.landing.start import Based
from lem.records.red import Inputs, Red, RedTest
from lem.store import places
from unit.landing.proposals import TESTED, UNTESTED, full, with_landing
from unit.landing.worlds import BASE, MOMENT, TIP, world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing.world import World
    from lem.records.record import Record

# The test of criterion 1, the file its line names, and a file of the change it does not name.
TEST_FILE = TESTED.tests[0].files[0]
CODE_FILE = "src/notes.py"


# C016, X013 and C017: the run of the proof, from its start to the record of the checks.


class Seen(NamedTuple):
    """What the code gives for one run: the refusal's code of a run that may not start; then
    whether the run holds, the code of its refusal, whether its test has a problem, the files
    of the change its problem names, the files the base run lacked, and whether the checks'
    record calls the test red on the base and green on the tip."""

    start: str | None
    ok: bool | None = None
    refused: str | None = None
    problem: bool | None = None
    named: tuple[str, ...] = ()
    lacked: tuple[str, ...] = ()
    red_on_base: bool | None = None
    green_on_tip: bool | None = None


class ProofCase(NamedTuple):
    """The criteria, what git shows of the worktree and the run (the changes nobody committed,
    the base, the files laid over the base and those the branch changed), the test's exits
    on the branch and on the base (None: no exit on the base), and what the code gives."""

    seen: Seen
    branch: int = 0
    on_base: int | None = 1
    criteria: tuple[Criterion, ...] = (TESTED, UNTESTED)
    dirty: str = ""
    base: str = BASE
    laid: tuple[str, ...] = (TEST_FILE,)
    changed: tuple[str, ...] = (CODE_FILE,)


def held(*, problem: bool, red_on_base: bool, green_on_tip: bool = True) -> Seen:
    """What a run that started gives: it holds when its test has no problem, and its base run
    lacks the change's code file."""
    return Seen(
        start=None,
        ok=not problem,
        refused=checks_red.CODE if problem else None,
        problem=problem,
        lacked=(CODE_FILE,),
        red_on_base=red_on_base,
        green_on_tip=green_on_tip,
    )


NO_REASON = Criterion(number=2, text="The file has one line.")
PROOFS = [
    pytest.param(
        ProofCase(held(problem=False, red_on_base=True)),
        id="c016-red-on-base-green-on-branch",
    ),
    pytest.param(
        ProofCase(held(problem=True, red_on_base=False), on_base=0),
        id="c016-passes-on-the-base",
    ),
    pytest.param(
        ProofCase(held(problem=True, red_on_base=True, green_on_tip=False), branch=2),
        id="c016-fails-on-the-branch",
    ),
    pytest.param(
        ProofCase(held(problem=True, red_on_base=True), on_base=126),
        id="c016-cannot-start-on-the-base-126",
    ),
    pytest.param(
        ProofCase(held(problem=True, red_on_base=True), on_base=127),
        id="c016-cannot-start-on-the-base-127",
    ),
    pytest.param(
        ProofCase(
            held(problem=True, red_on_base=False)._replace(named=(TEST_FILE,)),
            on_base=0,
            laid=(f"./{TEST_FILE}",),
            changed=(CODE_FILE, TEST_FILE),
        ),
        id="c016-passes-on-the-base-by-a-carried-file",
    ),
    pytest.param(
        ProofCase(held(problem=False, red_on_base=False), on_base=None),
        id="x013-no-exit-on-the-base",
    ),
    pytest.param(
        ProofCase(Seen(start=checks_red.CODE), criteria=(TESTED, NO_REASON)),
        id="c017-a-criterion-with-no-test-and-no-reason",
    ),
    pytest.param(
        ProofCase(Seen(start=checks_red.CODE), dirty=f" M {CODE_FILE}"),
        id="c017-an-uncommitted-change",
    ),
    pytest.param(
        ProofCase(Seen(start=checks_red.CODE), base=TIP), id="c017-the-base-is-the-tip"
    ),
]


def faked_git(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, case: ProofCase) -> None:
    """Give `checks_criteria.checked` the case's worktree, base and files in place of git."""
    monkeypatch.setattr(checks_criteria, "worktree_of", lambda *_: tmp_path)
    monkeypatch.setattr(bases, "bound", lambda *_: "main")
    monkeypatch.setattr(checks_red_places, "onto_of", lambda *_: "origin/main")
    monkeypatch.setattr(checks_git, "changed", lambda *_: case.dirty)
    monkeypatch.setattr(checks_red_places, "laid", lambda *_: case.laid)


def ran(run: checks_red_run.Run, case: ProofCase) -> RedTest:
    """The run's one test with its exits, as `Run.outcomes` gives it; a test with no exit on
    the base keeps only its exit on the branch."""
    test = run.tests[0]
    if case.on_base is None:
        return replace(test, on_branch=case.branch)
    carried = checks_red.overlaid(run.laid, run.changed)
    return checks_red_run.outcome(test, case.branch, case.on_base, run.kept[0], carried)


@pytest.mark.parametrize("case", PROOFS)
def test_proof(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, case: ProofCase
) -> None:
    faked_git(monkeypatch, tmp_path, case)
    made = full()
    criteria = replace(made.task.criteria, criteria=case.criteria)
    record = replace(made, task=replace(made.task, criteria=criteria))
    workspace = places.Workspace(checkout=tmp_path, lem=tmp_path, state=tmp_path)
    found = Inputs(tip=TIP, base=case.base)
    try:
        laid = checks_criteria.checked(workspace, record, found)
    except Refusal as refusal:
        seen = Seen(start=refusal.code)
    else:
        tests = checks_red.tests_of(case.criteria)
        run = checks_red_run.Run(
            checkout=tmp_path,
            folder=tmp_path,
            found=found,
            tests=tests,
            without=checks_red.without_of(case.criteria),
            digest="d1",
            laid=laid,
            changed=case.changed,
            kept=tuple(tmp_path / f"kept-{at}.log" for at, _ in enumerate(tests)),
        )
        red = run.red(MOMENT, (ran(run, case),), ())
        [test] = red.tests
        context = frame.Context(
            ports=Mock(), workspace=workspace, record=record, world=world()
        )
        refusal = checks_judge.criteria_refusal(context, red)
        [shown] = checks_judge.criteria_of(red, None)
        seen = Seen(
            start=None,
            ok=red.ok,
            refused=refusal.code if refusal else None,
            problem=test.problem is not None,
            named=tuple(one for one in case.changed if one in (test.problem or "")),
            lacked=red.run_without,
            red_on_base=shown.red_on_base,
            green_on_tip=shown.green_on_tip,
        )
    assert seen == case.seen


# C019, C020 and C021: the review's verdict on each test of the proof (`green_proof`), given
# through `review.decide` and read again by `green.found`.

# Criterion 1's test, its line under criterion 2, and a second line of criterion 1.
ONE = RedTest(
    criterion=1,
    command=TESTED.tests[0].command,
    files=(TEST_FILE,),
    on_branch=0,
    on_base=1,
    base_output="red/criterion-1.1-base.log",
    branch_output="red/criterion-1.1-branch.log",
)
SHARED = replace(ONE, criterion=2)
SECOND = replace(ONE, command=f"{ONE.command} --second")
# Criterion 1's test again, in another run with the same evidence: its words in other files.
AGAIN = replace(
    ONE,
    base_output="red/criterion-1.2-base.log",
    branch_output="red/criterion-1.2-branch.log",
)


def with_digest(test: RedTest, digest: str) -> RedTest:
    """`test` with `digest` as the masked digest of its branch output, built from its keys as
    a record is read, so that a release that reads past the key builds `test` itself."""
    keys = {**msgspec.to_builtins(test), "branch_digest": digest}
    return msgspec.convert(keys, RedTest)


# Criterion 1's test in a run that records the masked digest of its branch output: `OK` as the
# review read it, then `OK (skipped=1)` after a clean rebase (criterion 1 of the task
# skipped-test-voids-review).
READ = with_digest(ONE, "d" * 64)
SKIPPED = with_digest(ONE, "e" * 64)


def before_key(test: RedTest) -> str:
    """The key of a verdict on `test` as the release before computes and reads it, the formula
    of `green_proof.evidence` at the tag v0.4.35: it binds no output."""
    kept = test.branch_output is not None
    read = (test.criterion, test.command, test.files, test.on_base, kept)
    return files.digest(msgspec.json.encode(read))


def yes(test: RedTest) -> Judged:
    """The review's verdict that the failure of `test` on the base shows the change's
    absence."""
    return Judged(evidence=green_proof.evidence(test), shows=True, why="it fails on it")


class VerdictCase(NamedTuple):
    """The proof on record at the review, the review's verdicts, and what the code gives: the
    refusal's code of `review.decide`, or None; then, for a review it records, the subject of
    each `base-failure` reason of `green.found` on the proof on record `now` (None: the same
    proof). A silent attempt gives no verdict."""

    asked: tuple[RedTest, ...]
    given: tuple[Judged, ...]
    code: str | None
    unjudged: tuple[str, ...] = ()
    now: tuple[RedTest, ...] | None = None
    silent: bool = False


PROOF_CODE = "proof"
BASE_FAILURE = "base-failure"
VERDICTS = [
    pytest.param(
        VerdictCase((ONE, SECOND), (yes(ONE), yes(SECOND)), None),
        id="c019-one-verdict-for-each-test",
    ),
    pytest.param(
        VerdictCase((ONE, SECOND), (yes(ONE),), PROOF_CODE),
        id="c019-two-lines-of-a-criterion-and-one-verdict",
    ),
    pytest.param(
        VerdictCase((ONE, SHARED), (yes(ONE), yes(SHARED)), None),
        id="c019-one-command-under-two-criteria-two-verdicts",
    ),
    pytest.param(
        VerdictCase((ONE, SHARED), (yes(ONE),), PROOF_CODE),
        id="c019-one-command-under-two-criteria-one-verdict",
    ),
    pytest.param(
        VerdictCase((ONE, AGAIN), (yes(ONE),), None),
        id="c019-the-same-line-two-times-one-verdict",
    ),
    pytest.param(
        VerdictCase(
            (ONE,),
            (replace(yes(ONE), shows=False, why="a helper is absent"),),
            None,
            ("1",),
        ),
        id="c019-a-verdict-that-it-shows-nothing",
    ),
    pytest.param(
        VerdictCase((ONE,), (yes(ONE), yes(ONE)), PROOF_CODE),
        id="c020-a-duplicate-verdict",
    ),
    pytest.param(
        VerdictCase((ONE,), (yes(ONE), yes(replace(ONE, on_base=2))), PROOF_CODE),
        id="c020-a-verdict-on-evidence-not-there",
    ),
    pytest.param(VerdictCase((ONE,), (), PROOF_CODE), id="c020-no-verdict"),
    pytest.param(VerdictCase((), (), None), id="c020-no-proof-and-no-verdict"),
    pytest.param(
        VerdictCase((ONE,), (), None, ("1",), silent=True),
        id="c020-a-silent-attempt-gives-none",
    ),
    pytest.param(
        VerdictCase((ONE,), (yes(ONE),), None, now=(AGAIN,)),
        id="c021-other-words-of-the-output",
    ),
    pytest.param(
        VerdictCase(
            (ONE,),
            (yes(ONE),),
            None,
            ("1",),
            now=(replace(ONE, files=(TEST_FILE, "tests/helper.sh")),),
        ),
        id="c021-a-changed-test-file",
    ),
    pytest.param(
        VerdictCase((ONE,), (yes(ONE),), None, ("1",), now=(replace(ONE, on_base=2),)),
        id="c021-a-changed-base-exit",
    ),
    pytest.param(
        VerdictCase(
            (ONE,), (yes(ONE),), None, ("1",), now=(replace(ONE, branch_output=None),)
        ),
        id="c021-no-kept-branch-output",
    ),
    pytest.param(
        VerdictCase((READ,), (yes(READ),), None, ("1",), now=(SKIPPED,)),
        id="new-output-after-the-review",
    ),
    pytest.param(
        VerdictCase((ONE,), (yes(ONE),), None, ("1",), now=(READ,)),
        id="a-verdict-from-before-the-update-and-a-run-with-a-digest",
    ),
]


def proven(tests: tuple[RedTest, ...]) -> Record:
    """A standard-track task with no review yet and a run of the proof with `tests` on
    record."""
    made = with_landing(full(), reviews=(), filed=())
    red = Red(ok=True, at=MOMENT, digest="d1", inputs=Inputs(tip=TIP, base=BASE))
    criteria = replace(made.task.criteria, red=replace(red, tests=tests))
    return replace(made, task=replace(made.task, criteria=criteria))


def attempt(case: VerdictCase) -> Said:
    """The review's record of attempt 1 for `TIP`: a read that answered with the case's
    verdicts and no lowered bar, or a silent one."""
    made = Said(
        attempt=1,
        tip=TIP,
        kind="read",
        answered=("claude",),
        lowered=(),
        must=(),
        proof=case.given,
        careful=False,
        careful_why="it reaches no topic",
    )
    if not case.silent:
        return made
    return replace(
        made,
        answered=(),
        lowered=None,
        silent=(Named(name="codex", why="usage limit"),),
        careful=None,
        careful_why=None,
    )


@pytest.mark.parametrize("case", VERDICTS)
def test_proof_verdict(case: VerdictCase) -> None:
    record = proven(case.asked)
    made = review.decide(record, world(), attempt(case), review_due.Facts())
    code = made.code if isinstance(made, Refusal) else None
    assert code == case.code, made
    if not isinstance(made, Reviewed):
        return
    # Each verdict keeps the key the release before reads (AGENTS.md, two releases).
    asked = {green_proof.evidence(one): one for one in case.asked}
    kept = [before_key(asked[one.evidence]) for one in case.given]
    assert [one.evidence for one in made.proof] == kept
    later = proven(case.asked if case.now is None else case.now)
    found = green.found(with_landing(later, reviews=(made,)), (), world())
    unjudged = tuple(one.key.subject for one in found if one.key.kind == BASE_FAILURE)
    assert unjudged == case.unjudged


# Criterion 2 of the task skipped-test-voids-review: the review of the change read `READ` on
# `TIP`; a clean rebase carries it to `CARRIED`, where the test prints `SKIPPED`; after the short
# read, a second clean rebase carries the change to `CARRIED_AGAIN`, where it prints the same.
CARRIED, MOVED = "2" * 40, "a" * 40
CARRIED_AGAIN, MOVED_AGAIN = "3" * 40, "f" * 40
HOUR = timedelta(hours=1)
SKIP_WHY = "the test was skipped on the branch"
FACTS = review_due.Facts()


def carried(record: Record, tip: str, base: str, hours: int) -> tuple[Record, World]:
    """The record after a clean rebase onto `base` gave `tip`, which carried the review of the
    change on `TIP`, with the checks and a run that printed `SKIPPED` there, `hours` after the
    review; and the world of that tip."""
    at = MOMENT + hours * HOUR
    landing = record.landing or Landing()
    assert landing.checked is not None
    before = landing.based.tip if landing.based else TIP
    moved = with_landing(
        record,
        based=Based(
            tip=tip, base=base, before=before, carried=True, reviewed=TIP, at=at
        ),
        checked=replace(landing.checked, tip=tip, base=base),
    )
    inputs = Inputs(tip=tip, base=base)
    red = Red(ok=True, at=at, digest="d1", inputs=inputs, tests=(SKIPPED,))
    criteria = replace(moved.task.criteria, red=red)
    made = replace(moved, task=replace(moved.task, criteria=criteria))
    return made, world(tip=tip, base=base, local=tip, now=at)


def short_read(*, shows: bool, why: str) -> Said:
    """The short read's answer on `CARRIED`: one read with its verdict on `SKIPPED`."""
    judged = Judged(evidence=green_proof.evidence(SKIPPED), shows=shows, why=why)
    return Said(
        attempt=2,
        tip=CARRIED,
        kind="read",
        answered=("claude",),
        lowered=(),
        must=(),
        proof=(judged,),
        careful=False,
        careful_why="the careful call of round 1 stands",
    )


@pytest.mark.parametrize(
    ("shows", "why", "unjudged"),
    [
        pytest.param(True, "it ran", (), id="the-read-says-it-shows"),
        pytest.param(False, SKIP_WHY, ("1",), id="the-read-says-it-was-skipped"),
    ],
)
def test_new_output_gets_one_short_read(
    why: str, unjudged: tuple[str, ...], *, shows: bool
) -> None:
    """The review of the change leaves nothing open, and after a clean rebase its test prints
    new output: one short read is due, which counts no round. Its answer clears the criterion,
    or gives the reason with the criterion and the reader's why; a second clean rebase with
    the same output keeps the review held."""
    first = VerdictCase((READ,), (yes(READ),), None)
    round_one = review.decide(proven((READ,)), world(), attempt(first), FACTS)
    assert isinstance(round_one, Reviewed), round_one
    record, now = carried(with_landing(full(), reviews=(round_one,)), CARRIED, MOVED, 1)
    assert review.holds(record, now) == Due(step="read", why=review.LATER_RUN)
    assert review.floor_of(record, now, FACTS).kind == "read"
    read_at = replace(now, now=MOMENT + 2 * HOUR)
    read = review.decide(record, read_at, short_read(shows=shows, why=why), FACTS)
    assert isinstance(read, Reviewed), read
    after = with_landing(record, reviews=(round_one, read))
    assert review_due.rounds(after.landing or Landing()) == (round_one,)
    again, then = carried(after, CARRIED_AGAIN, MOVED_AGAIN, 3)
    for step, seen in ((after, read_at), (again, then)):
        assert isinstance(review.holds(step, seen), Held), review.holds(step, seen)
        found = green.found(step, (), seen)
        assert [one.key.subject for one in found] == list(unjudged)
        assert all(
            one.key.kind == BASE_FAILURE and why in (one.text or "") for one in found
        )
