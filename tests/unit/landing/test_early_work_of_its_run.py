"""The briefs after the checks take the early work only of the run that passed, on its own tip
and base, and the early read's own answer is never taken as the review's record
(`docs/plans/2026-12-12-first-read-starts-with-the-checks.md`, task 2; criteria 3, 4 and 5), and
the early page's draft goes to a folder of its run (task 1; criterion 2).

Criteria 3 and 4: `lem land read SLUG` names the early read's answer in its brief (`early`) only
when the run of the checks that passed on record is the run the early read began with. Each case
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

Criterion 5: `lem land read SLUG --record FILE` refuses the early read's answer by its own mark,
the key `early`, also on a fast task whose criterion has no test (the proof on record is empty,
and `model/landing/green_proof.py` passes an answer for it), and wherever the file lies: in its
run's folder, and as a copy at `reviews/review-1.json`.
"""

import json
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any
from unittest.mock import Mock

import msgspec
import pytest

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.app import wiring
from lem.app.landing import changes, frame, review
from lem.app.landing import world as landing_world
from lem.app.tasks import where
from lem.cli import lazy
from lem.kernel.errors import Refusal
from lem.model.landing import checks
from lem.model.landing.review_said import Said
from lem.records.landing.checks import Checked
from lem.records.landing.start import Based
from lem.store import places, steps, tasks
from unit.landing.owner_word import hermetic
from unit.landing.worlds import BRANCH, MOMENT, PREPARED, STARTED, TIP, task, world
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


def answer_of(tip: str, run: str, *, answered: tuple[str, ...] = ("claude",)) -> bytes:
    """The early read's answer for `run` on `tip`: the review's record of attempt 1, a read
    that found nothing, with the key `early` that marks it."""
    said = Said(
        attempt=1,
        tip=tip,
        kind="read",
        answered=answered,
        lowered=(),
        must=(),
        careful=False,
        careful_why="it reaches no topic",
    )
    return json.dumps({**msgspec.to_builtins(said), "early": run}).encode()


# ---- criteria 3 and 4: the early work of the run that passed, and of no other ----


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

    def committed(self, body: bytes) -> str:
        """A commit of the builder's repair on the task's branch."""
        (self.worktree / "login.py").write_bytes(body)
        made = self.git.commit(self.worktree, "fix: the login", ("login.py",))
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
    git = ModelGit.init(checkout, {"login.py": b"enabled = True\n"})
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
    answered: tuple[str, ...] = ("claude",),
    old_form: bool = False,
) -> Run:
    """One run of the checks on the tip now: while its step holds the task's lock, the session
    takes the line `lem: SLUG early` (`lem land early SLUG`) when `early`, and the early read
    writes its answer; then the run ends with `outcome`, written as the checks write it, its
    `run` left out in the form of the release before (`old_form`)."""
    state, tip = place.space.state, place.tip()
    with steps.step(state, SLUG, "checks", MOMENT) as holder:
        run = holder.run
        assert run is not None
        said = place.lem("land", "early", SLUG) if early else None
        if early:
            answer = place.folder / ANSWER.format(run)
            answer.parent.mkdir(parents=True, exist_ok=True)
            answer.write_bytes(answer_of(tip, run, answered=answered))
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
    place.landed(checked=msgspec.convert(fields, Checked))
    return Run(run=run, early=said)


def brief_of(place: Shop) -> dict[str, Any]:
    """The brief `lem land read SLUG` publishes, as the review agent reads it."""
    told = place.lem("land", "read", SLUG)
    assert (told["code"], told.get("ok")) == (0, True), told
    named = told["result"]["path"]
    return json.loads((place.folder / named).read_text(encoding="utf-8"))


def names_answer(early: object, run: str) -> bool:
    """Whether the brief's `early` names the early read's answer of `run`: as its path, or as
    a value of the object that carries it with its tip and base."""
    wanted = ANSWER.format(run)
    values = early.values() if isinstance(early, dict) else (early,)
    return any(isinstance(one, str) and one.endswith(wanted) for one in values)


def counts(place: Shop) -> tuple[Run, ...]:
    """The early read of the run that passed: its early work counts."""
    return (checks_ran(place, "passed", early=True),)


def silent(place: Shop) -> tuple[Run, ...]:
    """The early read of the run that passed, which no source answered."""
    return (checks_ran(place, "passed", early=True, answered=()),)


def again_on_the_same_tip(place: Shop) -> tuple[Run, ...]:
    """The run with the early read is red (the machine lacked a tool); the owner put the
    machine right, and the checks of the same tip ran again and passed, with no early read of
    their own."""
    first = checks_ran(place, "red", early=True)
    return (first, checks_ran(place, "passed", early=False))


def moved_tip(place: Shop) -> tuple[Run, ...]:
    """The run with the early read is red; a repair moved the tip, and the checks of the new
    tip passed, with no early read of their own."""
    first = checks_ran(place, "red", early=True)
    place.committed(b"enabled = None\n")
    place.based()
    return (first, checks_ran(place, "passed", early=False))


def old_form(place: Shop) -> tuple[Run, ...]:
    """The run with the early read passed, and its record has no `run`, as the release before
    writes it."""
    return (checks_ran(place, "passed", early=True, old_form=True),)


STORIES = {
    "the-run-that-passed": (counts, True),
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
    early = brief_of(place).get("early", MISSING)
    if taken:
        assert names_answer(early, runs[0].run), early
    else:
        assert early is None, early
    for one in runs:
        assert one.early is None or (one.early["code"], one.early.get("ok")) == (
            0,
            True,
        ), one.early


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


# ---- criterion 5: the early answer is no review's record ----


def fresh(tmp_path: Path) -> frame.Context:
    """A fast task whose checks passed with no review yet, its one criterion with no test, so
    that the proof on record is empty."""
    space = workspace(tmp_path / "shop")
    made = task(**{**PREPARED, "reviews": (), "filed": ()})
    assert all(one.no_test for one in made.task.criteria.criteria)
    stored = tasks.create(space.state, made)
    return frame.Context(ports=Mock(), workspace=space, record=stored, world=world())


@pytest.mark.parametrize(
    "lies",
    ["early/r-1/review.json", "reviews/review-1.json"],
    ids=["as-written", "a-copy"],
)
def test_a_copy_of_the_early_answer_is_refused_as_the_review_s_record(
    tmp_path: Path, lies: str
) -> None:
    context = fresh(tmp_path)
    path = context.folder / lies
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(answer_of(TIP, "r-1"))
    with pytest.raises(Refusal) as refused:
        review.taken(context, path=str(path))
    assert refused.value.code == "early-answer"
    after = tasks.read(context.workspace.state, SLUG).landing
    assert after is not None
    assert after.reviews == ()
