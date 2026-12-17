"""The landing takes the early work only of the run that passed, on its own tip
and base (`docs/plans/2026-12-12-first-read-starts-with-the-checks.md`, task 2; criteria 3 and
4), and the early page's draft goes to a folder of its run (task 1; criterion 2).

With proof to judge, `lem land read SLUG` names a valid early read in its brief. Without proof
it records the review itself, including the stop after three rounds with a must-fix
(`docs/plans/2026-12-17-fast-track-reuses-valid-review.md`, task 1). Each case
runs the landing's commands in this process, as the task's session runs them, over git's model:
`lem land early SLUG` while the checks' step holds the task's step lock with its run id
(`store/steps.py:step`), the early read's answer in the run's folder (`early/RUN/review.json`),
the end of the run as the checks write it (`Checked`, with its `run`), and then `lem land read
SLUG`. A red run, a run again on the same tip, a tip that moved, and a run on record in the form
of the release before (no `run`) each leave the early work out; so does an early answer that no
source answered.

Criterion 2: the briefs `lem land early SLUG` publishes name the draft's folder of the run,
`early/RUN/draft`, and no path under `explainer-draft/`, whose files `lem land explainer` names by
the tip alone: a late draft of a red run on the same tip cannot write over the files of the page
the pull request carries.
"""

import json
from dataclasses import dataclass
from functools import partial
from pathlib import PurePosixPath
from typing import TYPE_CHECKING, Any

import msgspec
import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.app import wiring
from lem.app.landing import changes, checks_criteria, checks_record, review_files
from lem.app.landing import world as landing_world
from lem.app.tasks import where
from lem.cli import lazy
from lem.kernel import clock
from lem.model.landing import checks, green_review, phases, review_run, stop_answer
from lem.ports.faults import Unanswered
from lem.records.journal.landing import CheckEnd, ReviewRound
from lem.records.journal.task import SpanMark
from lem.records.landing.checks import Checked
from lem.records.landing.review import Counts, Reviewed
from lem.records.landing.start import Based
from lem.records.red import Inputs, Red, RedTest
from lem.store import places, steps, tasks
from unit.landing.owner_word import hermetic
from unit.landing.test_review_stop import at, attempt
from unit.landing.worlds import (
    BRANCH,
    MOMENT,
    PROPOSED,
    PULL,
    SEEN,
    STARTED,
    task,
    world,
)
from unit.task.spaces import SETTINGS, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record
    from lem.store.places import Workspace

SLUG = "fix-the-login"
TEAM = SETTINGS + '[checks]\ncommands = ["true"]\n'
# Where the early read writes its answer, in the task's folder, by the run's id.
ANSWER = "early/{0}/review.json"
# The brief of a base that has no key `early`.
MISSING = "no key early"
HEADER = "Early read of run {run}, tip {tip}, range {base}..{tip}\n\n"
EMPTY_LISTS = "## Findings\n\nNone.\n\n## Outside this change\n\nNone.\n"
EVIDENCE = "## No test\n\n- Criterion 1: yes: `login.py:1` enables login.\n\n"
CLEAN = HEADER + EVIDENCE + EMPTY_LISTS
LOGIN = {
    "where": "login.py:enabled",
    "title": "Login disabled",
    "what": "Criterion 1 fails for every account.",
}
LOGIN_REPORT = """Early read of run `{run}`, tip `{tip}`, range `{base}..{tip}`.

## No test

- Criterion 1: no: `login.py:1` disables login.

## Findings

### Must-fix 1: Login disabled

- Where: `login.py:enabled`
- Why: Criterion 1 fails for every account.

## Outside this change

None.
"""
REJECTED = {
    "name": "t.py",
    "line": 5,
    "what": "test_login skipped",
    "reason": None,
    "holds": False,
    "why": "The builder gave no reason.",
}
REMOVAL = {"criterion": 1, "file": "tests/test_login.py", "test": "test_login"}
# A test file of the base, which the branch leaves as it is unless a case adds to it.
CART = "tests/test_cart.py"
CART_TESTS = b"def test_cart_total():\n    assert True\n"
# Where a branch moves the base's test file.
BASKET = "tests/test_basket.py"
NEW_CART_TEST = b"\n\ndef test_cart_empty():\n    assert True\n"
REMOVE_LISTS = EMPTY_LISTS.replace(
    "None.",
    """### Should 1: a test out of reach: test_login for criterion 1

- Where: `tests/test_login.py:test_login`
- Why: Delete this test. The change reaches no topic.
- Bar call: cheap: the landing deletes it""",
    1,
)
REMOVE_REPORT = HEADER + EVIDENCE + REMOVE_LISTS
REPLAY = """## Replay of criterion 1

- Command: `pytest tests/test_login.py`
- Tip: 1 passed
- Break: test_login failed with AssertionError
- Verdict: yes

"""
DIGEST = (
    HEADER
    + """The removal reaches no topic. One read covers the change.

## No test

- Criterion 1: yes: The schedule in `jobs.py:12` omits the weekly digest.

## Findings

One should. No must-fix or nit.

### Should 1: The example still names the weekly digest

- Where: `docs/example.md`, the sample schedule
- Why: The example lists the weekly digest
  after the task removed it.
- Bar call: under: Only a reader of the example
  sees the old name.

## Proof

No tests to judge.

## Outside this change

None.
"""
)


def answer_of(tip: str, run: str | None = None, **fields: object) -> bytes:
    """Step 8 asks for explicit counts and lists, even those Said would omit by default."""
    said = {
        "attempt": 1,
        "tip": tip,
        "kind": "read",
        "ran": [],
        "left_out": [],
        "answered": ["claude"],
        "silent": [],
        "must_fix": 0,
        "should": 0,
        "nit": 0,
        "must": [],
        "outside": [],
        "careful": False,
        "careful_why": "it reaches no topic",
        "bar": [],
        "proof": [],
        **fields,
    }
    if run is not None:
        said["early"] = run
    return json.dumps(said).encode()


# ---- the early work of the run that passed, and of no other ----


@dataclass
class Shop:
    """The fast task's workspace, its worktree in git's model, and the base it lands on."""

    space: Workspace
    git: ModelGit
    worktree: Path
    base: str
    capsys: pytest.CaptureFixture[str]

    @property
    def folder(self) -> Path:
        return places.task_folder(self.space.state, SLUG)

    def tip(self) -> str:
        found = self.git.tip(self.worktree, "HEAD")
        assert found is not None
        return found

    def record(self) -> Record:
        return tasks.read(self.space.state, SLUG)

    def landed(self, **fields: object) -> None:
        """The landing's `fields` written over the record as it is now."""
        before = self.record()

        def change(record: Record) -> Record:
            return changes.landing(record, **fields)

        tasks.update(self.space.state, SLUG, change, before.revision)

    def based(self) -> None:
        """The base step's record on the tip now: no rebase was due."""
        tip = self.tip()
        self.landed(
            based=Based(tip=tip, base=self.base, before=tip, carried=False, at=MOMENT)
        )

    def committed(
        self, body: bytes, path: str = "login.py", message: str = "fix: the login"
    ) -> str:
        """A commit of the builder's on the task's branch."""
        (self.worktree / path).parent.mkdir(parents=True, exist_ok=True)
        (self.worktree / path).write_bytes(body)
        made = self.git.commit(self.worktree, message, (path,))
        assert isinstance(made, str), made
        return made

    def lem(self, *argv: str) -> dict[str, Any]:
        """`lem --repo CHECKOUT ARGV` in this process: its envelope, with its exit code; the
        envelope is empty when the command printed none (Click's error for a command it does
        not know)."""
        code = lazy.main(["--repo", str(self.space.checkout), *argv])
        out = self.capsys.readouterr().out
        return {**(json.loads(out) if out.strip() else {}), "code": code}


def shop(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> Shop:
    """The fast task fix-the-login, whose landing started and took its base, its branch one
    commit ahead of main, with no run of the checks yet; the ports bound to git's model."""
    hermetic(monkeypatch)
    checkout = tmp_path / "shop"
    git = ModelGit.init(checkout, {"login.py": b"enabled = True\n", CART: CART_TESTS})
    space = workspace(checkout, TEAM)
    tasks.create(space.state, task(started=STARTED))
    worktree = where.worktree(space, SLUG)
    git.worktree_add(checkout, worktree, BRANCH, "main")
    base = git.tip(checkout, "refs/heads/main")
    assert base is not None
    made = Shop(space=space, git=git, worktree=worktree, base=base, capsys=capsys)
    made.committed(b"enabled = False\n")
    made.based()
    monkeypatch.setattr(
        wiring, "bound", lambda _place: fake_ports(git, LocalForge(remote=git))
    )
    monkeypatch.chdir(tmp_path)
    return made


@dataclass(frozen=True)
class Run:
    """A run of the checks: its id, and what `lem land early` said while it held the lock."""

    run: str
    early: dict[str, Any] | None


def checks_ran(
    place: Shop,
    outcome: str,
    *,
    early: bool,
    report: str | None = None,
    old_form: bool = False,
    **answer_fields: object,
) -> Run:
    """One run of the checks on the tip now: while its step holds the task's lock, the session
    takes the line `lem: SLUG early` (`lem land early SLUG`) when `early`, and the early read
    writes its answer (JSON alone for the two briefs of `briefs.py` unless given a report).
    Then the run ends with `outcome`, written as the checks write it, its
    `run` left out in the form of the release before (`old_form`)."""
    state, tip = place.space.state, place.tip()
    with steps.step(state, SLUG, "checks", MOMENT) as holder:
        run = holder.run
        assert run is not None
        said = place.lem("land", "early", SLUG) if early else None
        if early:
            assert said is not None and (said["code"], said.get("ok")) == (0, True), (
                said
            )
            answer = place.folder / ANSWER.format(run)
            answer.parent.mkdir(parents=True, exist_ok=True)
            answer.write_bytes(answer_of(tip, run, **answer_fields))
            if report is not None:
                body = report.format(run=run, tip=tip, base=place.base)
                answer.with_suffix(".md").write_text(body, encoding="utf-8")
    rules = landing_world.rules(place.space)
    fields: dict[str, object] = {
        "tip": tip,
        "tree": place.git.tree(place.worktree, tip),
        "base": place.base,
        "inputs": checks.inputs(rules),
        "outcome": outcome,
        "at": msgspec.to_builtins(MOMENT),
    }
    if not old_form:
        fields["run"] = run
    checked = msgspec.convert(fields, Checked)
    end = CheckEnd(
        at=MOMENT, outcome=checked.outcome, say="done", run=checked.run, tip=tip
    )
    change = partial(checks_record.checked, run=checked, end=end)
    tasks.update(state, SLUG, change, place.record().revision)
    return Run(run=run, early=said)


def brief_of(place: Shop) -> dict[str, Any]:
    """The brief `lem land read SLUG` publishes, as the review agent reads it."""
    told = place.lem("land", "read", SLUG)
    assert (told["code"], told.get("ok")) == (0, True), told
    assert told["next"]["do"] == "spawn"
    assert told["next"]["job"] == "review"
    record = place.record()
    assert record.landing is not None and not record.landing.reviews
    named = told["result"]["path"]
    return json.loads((place.folder / named).read_text(encoding="utf-8"))


def names_answer(early: object, run: str) -> bool:
    """Whether the brief's `early` names the early read's answer of `run`: as its path, or as
    a value of the object that carries it with its tip and base."""
    wanted = ANSWER.format(run)
    values = early.values() if isinstance(early, dict) else (early,)
    return any(isinstance(one, str) and one.endswith(wanted) for one in values)


def digest(place: Shop, report: str = DIGEST) -> tuple[Run, ...]:
    """The weekly digest's one should, with as much of the report as the reader wrote."""
    return (checks_ran(place, "passed", early=True, report=report, should=1),)


def missing_count(place: Shop, *, clean: bool = False) -> tuple[Run, ...]:
    runs = answered(place) if clean else digest(place)
    path = place.folder / ANSWER.format(runs[0].run)
    answer = json.loads(path.read_bytes())
    del answer["should"]
    path.write_bytes(json.dumps(answer).encode())
    return runs


def new_topic(place: Shop) -> tuple[Run, ...]:
    runs = digest(place)
    settings = place.space.checkout / ".lem/settings.toml"
    settings.write_text(
        TEAM + '[flow]\ntopics = ["The schedule is wrong."]\n', encoding="utf-8"
    )
    return runs


def json_alone(place: Shop) -> tuple[Run, ...]:
    runs = digest(place)
    path = place.folder / ANSWER.format(runs[0].run)
    raw = place.lem("land", "read", SLUG, "--record", str(path))
    assert (raw["code"], raw["refusal"]["code"]) == (1, "early-answer")
    path.with_suffix(".md").unlink()
    return runs


def with_proof(place: Shop) -> None:
    """The review must judge u.py. Its verdict cannot supply a missing must-fix for t.py."""
    test = RedTest(
        criterion=1,
        command="python u.py",
        files=("u.py",),
        on_branch=0,
        on_base=1,
        base_output="base.txt",
        branch_output="branch.txt",
    )
    (place.folder / "base.txt").write_text("AssertionError\n", encoding="utf-8")
    (place.folder / "branch.txt").write_text("Ran 0 tests\n", encoding="utf-8")
    proof = Red(
        ok=True,
        at=MOMENT,
        digest="d",
        inputs=Inputs(tip=place.tip(), base=place.base),
        tests=(test,),
    )
    before = place.record()
    change = partial(checks_criteria.with_red, made=proof, ran=before, now=MOMENT)
    tasks.update(place.space.state, SLUG, change, before.revision)


def answered(
    place: Shop, *, report: str = CLEAN, proof: bool = False, **fields: object
) -> tuple[Run, ...]:
    run = checks_ran(
        place, "passed", early=True, report=report, old_form=False, **fields
    )
    if proof:
        with_proof(place)
    return (run,)


def removal(
    place: Shop,
    test: str,
    added: bytes | None,
    *,
    proof: bool = False,
    path: str = CART,
) -> tuple[Run, ...]:
    """The early read asks to delete `test` of the file `path`, after the branch wrote `added`
    into the base's test file, or left it as the base has it (None)."""
    if added is not None:
        place.committed(CART_TESTS + added, CART, "test: the cart")
        place.based()
    lists = REMOVE_LISTS.replace("tests/test_login.py:test_login", f"{path}:{test}")
    return answered(
        place,
        report=HEADER + EVIDENCE + lists.replace("test_login for", f"{test} for"),
        proof=proof,
        should=1,
        out_of_reach=[dict(REMOVAL, file=path, test=test)],
    )


def moved(place: Shop) -> tuple[Run, ...]:
    """The branch moves the base's test file to `tests/test_basket.py`, and the early read asks
    to delete test_cart_total there."""
    (place.worktree / CART).unlink()
    (place.worktree / BASKET).write_bytes(CART_TESTS)
    made = place.git.commit(place.worktree, "test: the basket", (CART, BASKET))
    assert isinstance(made, str), made
    place.based()
    return removal(place, "test_cart_total", None, proof=True, path=BASKET)


def renamed(place: Shop) -> tuple[Run, ...]:
    """The branch renames the base's test_cart_total to test_cart_sum, and the early read asks
    to delete test_cart_sum."""
    place.committed(CART_TESTS.replace(b"total", b"sum"), CART, "test: the cart")
    place.based()
    return removal(place, "test_cart_sum", None, proof=True)


def login_test_added(place: Shop) -> tuple[Run, ...]:
    """The branch adds test_login, which the early read finds out of reach."""
    place.committed(b"def test_login():\n    assert True\n", "tests/test_login.py")
    place.based()
    return answered(
        place,
        proof=True,
        report=REMOVE_REPORT,
        should=1,
        out_of_reach=[REMOVAL],
        answered=["bugs"],
        silent=[{"name": "adversarial", "why": "usage limit"}],
    )


def replay(
    place: Shop, evidence: str = "", *, removed: bool = False
) -> tuple[Run, ...]:
    """Criterion 1's proof is test_login on the base. `removed` also asks to delete it."""

    def caught(record: Record) -> Record:
        criteria = record.task.criteria
        [criterion] = criteria.criteria
        reason = "caught by test_login in `tests/test_login.py`, run with `pytest tests/test_login.py`"
        changed = replace(criteria, criteria=(replace(criterion, no_test=reason),))
        return replace(record, task=replace(record.task, criteria=changed))

    tasks.update(place.space.state, SLUG, caught, place.record().revision)
    if removed:
        report = HEADER + evidence + REMOVE_LISTS
        return answered(place, report=report, should=1, out_of_reach=[REMOVAL])
    return answered(place, report=HEADER + evidence + EMPTY_LISTS)


def silent(place: Shop) -> tuple[Run, ...]:
    """The early read of the run that passed, which no source answered."""
    return (checks_ran(place, "passed", early=True, report=CLEAN, answered=()),)


def again_on_the_same_tip(place: Shop) -> tuple[Run, ...]:
    """The run with the early read is red (the machine lacked a tool); the owner put the
    machine right, and the checks of the same tip ran again and passed, with no early read of
    their own."""
    first = checks_ran(place, "red", early=True, report=CLEAN)
    return (first, checks_ran(place, "passed", early=False))


def moved_tip(place: Shop) -> tuple[Run, ...]:
    """The run with the early read is red; a repair moved the tip, and the checks of the new
    tip passed, with no early read of their own."""
    first = checks_ran(place, "red", early=True, report=CLEAN)
    place.committed(b"enabled = None\n")
    place.based()
    return (first, checks_ran(place, "passed", early=False))


def old_form(place: Shop) -> tuple[Run, ...]:
    """The run with the early read passed, and its record has no `run`, as the release before
    writes it."""
    return (checks_ran(place, "passed", early=True, report=CLEAN, old_form=True),)


STORIES = {
    "the-run-that-passed": (partial(answered, proof=True), True),
    "no-criterion-evidence": (partial(answered, report=HEADER + EMPTY_LISTS), False),
    "verdict-alone": (
        partial(answered, report=CLEAN.replace("`login.py:1` enables login.", "")),
        False,
    ),
    "evidence-alone": (partial(answered, report=CLEAN.replace("yes: ", "")), False),
    "no-without-must-fix": (
        partial(answered, report=CLEAN.replace("yes:", "no:"), proof=True),
        False,
    ),
    "rejected-bar-with-proof-due": (
        partial(answered, proof=True, bar=[REJECTED]),
        False,
    ),
    "new-topic-same-floor": (new_topic, False),
    "json-alone": (json_alone, False),
    "missing-should-count": (missing_count, False),
    "missing-explicit-zero": (partial(missing_count, clean=True), False),
    "silent-and-answered": (
        partial(
            answered,
            kind="round",
            ran=[{"name": "focused", "why": "login"}],
            answered=["adversarial"],
            silent=[
                {"name": name, "why": "usage limit"} for name in ("bugs", "adversarial")
            ],
        ),
        False,
    ),
    "unrelated-must-fix-with-proof": (
        partial(
            answered,
            proof=True,
            report=LOGIN_REPORT,
            must_fix=1,
            must=[LOGIN],
            bar=[REJECTED],
        ),
        False,
    ),
    "missing-removal": (partial(answered, report=REMOVE_REPORT, should=1), False),
    "unreported-removal": (partial(answered, out_of_reach=[REMOVAL]), False),
    "removal-with-proof": (login_test_added, True),
    "removal-of-a-test-the-branch-adds-to-a-base-file": (
        partial(removal, test="test_cart_empty", added=NEW_CART_TEST, proof=True),
        True,
    ),
    # A test of the base is no test the branch adds, whether the branch leaves its file as
    # the base has it or adds another test beside it.
    "removal-of-a-base-test": (
        partial(removal, test="test_cart_total", added=None),
        False,
    ),
    "removal-of-a-base-test-in-a-changed-file": (
        partial(removal, test="test_cart_total", added=NEW_CART_TEST),
        False,
    ),
    # A base test at a new path or under a new name is still no test the branch adds.
    "removal-of-a-base-test-the-branch-moves": (moved, False),
    "removal-of-a-base-test-the-branch-renames": (renamed, False),
    "different-removal": (
        partial(
            answered,
            report=REMOVE_REPORT,
            should=1,
            out_of_reach=[dict(REMOVAL, criterion=2)],
        ),
        False,
    ),
    "nonexistent-criterion": (
        partial(
            answered,
            report=REMOVE_REPORT.replace("for criterion 1", "for criterion 2"),
            should=1,
            out_of_reach=[dict(REMOVAL, criterion=2)],
        ),
        False,
    ),
    "missing-replay": (replay, False),
    "replay-rejected-without-must-fix": (
        partial(replay, evidence=REPLAY.replace("Verdict: yes", "Verdict: no")),
        False,
    ),
    # The base test that proves criterion 1 is no test the branch adds: its deletion
    # would leave the criterion with no proof and no reader of that deletion.
    "removal-of-the-caught-by-proof": (
        partial(replay, evidence=REPLAY, removed=True),
        False,
    ),
    "missing-break-output": (
        partial(
            replay, evidence=REPLAY.replace("test_login failed with AssertionError", "")
        ),
        False,
    ),
    "title-only": (partial(digest, report=DIGEST.split("- Where:")[0]), False),
    "before-bar-call": (partial(digest, report=DIGEST.split("- Bar call:")[0]), False),
    "bar-call-absent": (
        partial(
            digest,
            report=DIGEST.split("- Bar call:")[0] + "## Outside this change\n\nNone.\n",
        ),
        False,
    ),
    "wrong-range": (partial(digest, report=DIGEST.replace("{base}", "{tip}")), False),
    "no-source-answered": (silent, False),
    "a-red-run-then-again-on-the-same-tip": (again_on_the_same_tip, False),
    "a-red-run-then-a-moved-tip": (moved_tip, False),
    "a-run-of-the-form-before": (old_form, False),
}


@pytest.mark.parametrize("story", STORIES.values(), ids=STORIES.keys())
def test_the_review_s_brief_takes_the_early_read_only_of_the_run_that_passed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    story: tuple[Any, bool],
) -> None:
    told, taken = story
    place = shop(tmp_path, monkeypatch, capsys)
    runs = told(place)
    proof_expected = place.record().task.criteria.red is not None
    brief = brief_of(place)
    if proof_expected:
        [proof] = brief["inputs"]["proof"]
        assert proof["files"] == ["u.py"]
        assert proof["evidence"]
    early = brief.get("early", MISSING)
    if taken:
        assert names_answer(early, runs[0].run), early
    else:
        assert early is None, early


def read_as_git(model: ModelGit, where: Path, rev: str, path: str) -> bytes | None:
    """A file at a commit as `GitFacts.show` reads it: git exits 128 for an empty path, a path
    outside the repository and a folder of the tree, which the model reads as no file."""
    tree = model.objects[model.must(where, rev)].tree
    outside = not path or path.startswith("/") or ".." in PurePosixPath(path).parts
    if outside or any(one.startswith(f"{path}/") for one in tree):
        raise Unanswered("git", f"fatal: {path!r} is no file of the repository")
    return tree.get(path)


@pytest.mark.parametrize(
    "path", ["/tmp/test_cart.py", "../test_cart.py", "tests", "``"]
)
def test_an_early_removal_git_cannot_read_gives_the_whole_review(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    path: str,
) -> None:
    place = shop(tmp_path, monkeypatch, capsys)
    monkeypatch.setattr(place.git, "show", partial(read_as_git, place.git))
    removal(place, "test_cart_total", None, proof=True, path=path)
    assert brief_of(place)["early"] is None


def test_a_pass_records_the_weekly_digest_should_without_a_second_reader(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    place = shop(tmp_path, monkeypatch, capsys)
    [passed] = digest(place)
    source = place.folder / ANSWER.format(passed.run)
    answer = json.loads(source.read_bytes())
    del answer["early"]
    report = source.with_suffix(".md").read_text(encoding="utf-8")

    told = place.lem("land", "read", SLUG)
    assert told["code"] == 0, told
    assert told["next"]["do"] == "run"
    assert told["next"]["command"] == f"lem land explainer {SLUG}"
    record = place.record()
    assert record.landing is not None
    [review] = record.landing.reviews
    assert msgspec.convert(told["result"], Reviewed) == review
    assert review.counts == Counts(should=1)
    assert review.answered == ("claude",)
    assert review.review is not None
    formal = place.folder / "reviews/review-1.json"
    assert json.loads(formal.read_bytes()) == answer
    assert formal.read_bytes() == (place.folder / review.review).read_bytes()
    path = review_files.report(place.folder, record, 1)
    assert path is not None and place.folder / path == formal.with_suffix(".md")
    published = (place.folder / path).read_text(encoding="utf-8")
    assert passed.run in published.splitlines()[0]
    assert report in published

    # A proposal of the very tip this review covered still needs its own merge read.
    tip = place.tip()
    proposal = replace(PROPOSED, tip=tip, base=place.base, at=review.at)
    opened = changes.landing(
        record, phase="open", proposed=proposal, pushed=tip, pull=PULL
    )
    seen = world(tip=tip, base=place.base, local=tip, pull=replace(SEEN, head=tip))
    assert phases.due(opened, seen).step == "merge-review"


@pytest.mark.parametrize(
    ("decision", "complete"),
    [
        ("", False),
        ("- Must-fix 1: resolved", False),
        ("- Must-fix 2: resolved: `login.py:1` enables login.", False),
        ("- Must-fix 1: open: Login still fails.", False),
        ("- Must-fix 1: declined: The code is unreachable.", False),
        ("- Must-fix 1: resolved: `login.py:1` enables login.", True),
    ],
)
def test_a_repair_accounts_for_the_previous_must_fix(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    decision: str,
    *,
    complete: bool,
) -> None:
    place = shop(tmp_path, monkeypatch, capsys)
    answered(place, report=LOGIN_REPORT, must_fix=1, must=[LOGIN])
    assert place.lem("land", "read", SLUG)["result"]["counts"]["must_fix"] == 1
    place.committed(b"enabled = True\n# repaired\n")
    place.based()
    previous = f"## Review 1\n\n{decision}\n\n" if decision else ""
    checks_ran(
        place,
        "passed",
        early=True,
        report=HEADER + previous + EVIDENCE + EMPTY_LISTS,
        attempt=2,
        kind="round",
        ran=[{"name": "focused", "why": "login"}],
        answered=["bugs", "adversarial"],
    )
    told = place.lem("land", "read", SLUG)
    assert told["ok"], told
    if complete:
        assert told["next"]["do"] == "run"
        assert told["result"]["attempt"] == 2
    else:
        assert told["next"]["do"] == "spawn"
        brief = json.loads((place.folder / told["result"]["path"]).read_bytes())
        assert brief["early"] is None
        assert brief["reads"][0]["must"][0]["title"] == LOGIN["title"]


REPAIR_MESSAGE = """fix(login): enable login

repair of: review 1
rule: Login stays enabled for every account.
search: rg -n enabled
- login.py:enabled: fixed"""
SEARCHED = "- Search: one match, `login.py:1`"


@pytest.mark.parametrize(
    ("verdicts", "complete"),
    [
        ("", False),
        (f"## Repair list 1\n\n{SEARCHED}\n", False),
        (f"## Repair list 1\n\n{SEARCHED}\n- Place 1: holds\n", False),
        ("## Repair list 1\n\n- Place 1: holds: `login.py:1` is True.\n", False),
        (f"## Repair list 1\n\n{SEARCHED}\n- Place 1: breaks: It is False.\n", False),
        (
            f"## Repair list 1\n\n{SEARCHED}\n- Place 1: holds: `login.py:1` is True.\n",
            True,
        ),
    ],
)
def test_an_early_read_gives_each_place_of_a_repair_s_list_its_verdict(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    verdicts: str,
    *,
    complete: bool,
) -> None:
    place = shop(tmp_path, monkeypatch, capsys)
    place.committed(b"enabled = True\n", message=REPAIR_MESSAGE)
    place.based()
    report = HEADER + EVIDENCE + (f"{verdicts}\n" if verdicts else "") + EMPTY_LISTS
    checks_ran(place, "passed", early=True, report=report)
    told = place.lem("land", "read", SLUG)
    assert told["ok"], told
    if complete:
        assert told["next"]["do"] == "run"
    else:
        assert told["next"]["do"] == "spawn"
        brief = json.loads((place.folder / told["result"]["path"]).read_bytes())
        assert brief["early"] is None
        assert [one["rule"] for one in brief["inputs"]["repairs"]] == [
            "Login stays enabled for every account."
        ]


def test_a_proof_refusal_keeps_the_early_read_in_the_same_brief(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    place = shop(tmp_path, monkeypatch, capsys)
    [run] = answered(place, proof=True)
    first = brief_of(place)
    assert names_answer(first["early"], run.run)
    path = place.folder / first["record"]
    agent = answer_of(place.tip())
    path.write_bytes(agent)
    refused = place.lem("land", "read", SLUG, "--record", first["record"])
    assert refused["refusal"]["code"] == "proof"
    retry = brief_of(place)
    assert retry["inputs"]["proof"] == first["inputs"]["proof"]
    assert retry["early"] == first["early"]
    assert path.read_bytes() == agent
    assert len([one for one in place.record().task.spans if one.name == "review"]) == 1


def test_a_restart_ends_the_interrupted_review_before_the_next_brief(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    place = shop(tmp_path, monkeypatch, capsys)
    checks_ran(place, "passed", early=True)
    monkeypatch.setattr(clock, "now", lambda: at(1))
    brief_of(place)
    monkeypatch.setattr(clock, "now", lambda: at(2))
    moved = place.lem("task", "move", SLUG, "ready", "--start-over", "retry landing")
    assert moved["ok"], moved
    monkeypatch.setattr(clock, "now", lambda: at(3))
    assert place.lem("land", "start", SLUG)["ok"]
    brief = brief_of(place)
    intervals = [one for one in place.record().task.spans if one.name == "review"]
    assert [(one.start, one.end) for one in intervals] == [
        (at(1), at(2)),
        (at(3), None),
    ]
    (place.folder / brief["record"]).write_bytes(answer_of(place.tip()))
    monkeypatch.setattr(clock, "now", lambda: at(4))
    result = place.lem("land", "read", SLUG, "--record", brief["record"])
    assert result["ok"], result
    record = place.record()
    assert [one.end for one in record.task.spans if one.name == "review"] == [
        at(2),
        at(4),
    ]
    marks = [
        (one.edge, one.at)
        for one in record.journal
        if isinstance(one, SpanMark) and one.name == "review"
    ]
    assert marks == [("start", at(1)), ("end", at(2)), ("start", at(3)), ("end", at(4))]


def test_a_start_over_keeps_the_pass_but_needs_a_new_review(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    place = shop(tmp_path, monkeypatch, capsys)
    [run] = answered(place, report=LOGIN_REPORT, must_fix=1, must=[LOGIN])
    assert place.lem("land", "read", SLUG)["next"]["do"] == "run"
    moved = place.lem("task", "move", SLUG, "ready", "--start-over", "retry landing")
    assert moved["ok"], moved
    assert place.lem("land", "start", SLUG)["ok"]
    assert brief_of(place)["early"] is None
    landing = place.record().landing
    assert landing and landing.checked and landing.checked.run == run.run
    assert len(review_run.rounds(landing)) == 1


@pytest.mark.parametrize("already_written", [True, False])
def test_a_late_early_report_cannot_replace_the_assigned_review(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    *,
    already_written: bool,
) -> None:
    place = shop(tmp_path, monkeypatch, capsys)
    run = checks_ran(place, "passed", early=True)
    brief = brief_of(place)
    assert brief["early"] is None
    early = place.folder / ANSWER.format(run.run)
    early.with_suffix(".md").write_text(
        CLEAN.format(run=run.run, tip=place.tip(), base=place.base), encoding="utf-8"
    )
    path = place.folder / brief["record"]
    agent = answer_of(place.tip(), must_fix=1, must=[LOGIN])

    def publish() -> None:
        path.write_bytes(agent)
        path.with_suffix(".md").write_text("Login disabled", encoding="utf-8")

    if already_written:
        publish()
    assert brief_of(place)["early"] is None
    if not already_written:
        publish()
    result = place.lem("land", "read", SLUG, "--record", brief["record"])
    assert result["result"]["counts"]["must_fix"] == 1
    report = path.with_suffix(".md")
    assert review_files.report(place.folder, place.record(), 1) == report.relative_to(
        place.folder
    )
    assert report.read_text(encoding="utf-8") == "Login disabled"


def test_a_complete_replay_survives_an_interrupted_copy(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    place = shop(tmp_path, monkeypatch, capsys)
    replay(place, REPLAY)
    formal = place.folder / "reviews/review-1.md"
    formal.parent.mkdir(exist_ok=True)
    formal.write_text("partial copy", encoding="utf-8")
    result = place.lem("land", "read", SLUG)
    assert result["next"]["do"] == "run"
    assert REPLAY in formal.read_text(encoding="utf-8")


def test_the_third_must_fix_stops_once_across_starts_and_repair_keeps_the_defect(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(clock, "now", lambda: at(3))
    place = shop(tmp_path, monkeypatch, capsys)
    place.landed(archived=(attempt(1, 2), attempt(2, 1)))
    defect = LOGIN
    checks_ran(
        place, "passed", early=True, report=LOGIN_REPORT, must_fix=1, must=[defect]
    )
    told = place.lem("land", "read", SLUG)
    assert told["code"] == 0, told
    assert told["next"]["do"] == "wait"
    diff = place.folder / "stops/round-3.diff"
    assert str(diff) in told["say"] and diff.is_file()
    stopped = place.record()
    assert stopped.task.hold is not None
    assert place.lem("land", "next", SLUG)["result"]["step"] == "wait"
    assert place.lem("land", "read", SLUG)["refusal"]["code"] == "not-due"
    resumed = place.record()
    assert resumed.task.hold == stopped.task.hold
    assert resumed.landing is not None
    assert review_run.stop(resumed.landing) == review_run.Stop(
        round=3, counts=(2, 1, 1)
    )
    [review] = resumed.landing.reviews
    [must] = review.must
    assert (must.where, must.title, must.what) == (
        defect["where"],
        defect["title"],
        defect["what"],
    )
    assert [
        entry.review for entry in resumed.journal if isinstance(entry, ReviewRound)
    ] == [review]
    [span] = [span for span in resumed.task.spans if span.name == "review"]
    assert span.end == review.at

    repair = partial(stop_answer.repaired, number=3, now=at(4))
    requested = tasks.update(place.space.state, SLUG, repair, resumed.revision)
    assert [reason.key.kind for reason in green_review.review(requested, None)] == [
        "must-fix"
    ]
    due = place.lem("land", "next", SLUG)
    assert due["result"]["step"] == "review-fix"
    assert due["next"]["paths"] == [str(place.folder / "reviews/review-1.md")]


# ---- criterion 2: the early page's draft has a folder of its run ----


def strings(found: object) -> list[str]:
    """Each string of a JSON value, at any depth."""
    if isinstance(found, str):
        return [found]
    if isinstance(found, dict):
        return [one for value in found.values() for one in strings(value)]
    if isinstance(found, list):
        return [one for value in found for one in strings(value)]
    return []


def test_the_early_page_s_draft_goes_to_the_folder_of_its_run(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    place = shop(tmp_path, monkeypatch, capsys)
    before = set(place.folder.rglob("*.json"))
    with steps.step(place.space.state, SLUG, "checks", MOMENT) as holder:
        said = place.lem("land", "early", SLUG)
    published = sorted(set(place.folder.rglob("*.json")) - before)
    named = [
        one
        for path in published
        for one in strings(json.loads(path.read_text(encoding="utf-8")))
    ]
    draft = f"early/{holder.run}/draft"
    assert [one for one in named if draft in one] != [], named
    assert [one for one in named if "explainer-draft" in one] == [], named
    assert (said["code"], said.get("ok")) == (0, True), said
