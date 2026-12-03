"""The checks judge what no command can change before their first command (the repair plan of
2026-12-01, R1): a check of the criteria that does not hold and a bar lowered with no reason end
the run before the project's commands start, with the refusal and the record of a run refused
after them. What judges the commands themselves, a changed tree and criteria that changed while
they ran, still comes after them, and a passed run keeps the evidence it kept before.

The task is the skeleton's fast-track task taken to the step `checks`
(`tests/journeys/landing/test_checks.py`), and for the standard track the same task with its
criteria in a plan its record names.
"""

import fcntl
import os
import re
from typing import TYPE_CHECKING, Any

import pytest

from fakes.repo import run_git
from journeys.landing.test_checks import (
    checks,
    committed,
    criteria_tests,
    polish,
    record_of,
    recorded_tests,
    settings,
    standard,
)
from journeys.test_skeleton import SLUG, World, made, upto
from lem.app.landing import (
    checks_bar,
    checks_criteria,
    checks_gate,
    checks_judge,
    checks_place,
    checks_red_places,
    checks_run,
)
from lem.kernel import folders
from lem.model.landing import checks_red, green_checks
from lem.records.criterion import CriterionTest
from lem.store import tasks

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from journeys.landing.test_checks import Envelope
    from lem.app.landing import frame
    from lem.records.landing.checks import Outcome

TEST = CriterionTest(command="sh tests/check.sh", files=("tests/check.sh",))
LINE = "   - test: `sh tests/check.sh` in `tests/check.sh`\n"
# A mark that lowers the bar, written in two parts so that this file holds none.
LOWERS = "import os  # " + "noqa\n"
SHA = re.compile("^[0-9a-f]{40}$")
# The fields of a run of the checks that the check of the criteria and the bar write.
EARLY = ("criteria", "lowered", "bar_base", "edited", "not_covered", "size")


@pytest.fixture
def world(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> World:
    """The skeleton's task, up to the step `checks`, on a machine with no load gate
    (`tests/journeys/conftest.py`)."""
    made_world = made(tmp_path, monkeypatch)
    upto(capsys, made_world, "checks")
    return made_world


def marker_of(world: World) -> Path:
    """The file the one command of the checks makes, so that a case sees whether it ran."""
    marker = world.folder / "ran"
    settings(world, f'["touch {marker}"]')
    return marker


def check_end(world: World) -> dict[str, Any]:
    """The newest end of a run of the checks in the task's journal."""
    journal = record_of(world)["journal"]
    return next(entry for entry in reversed(journal) if entry["kind"] == "check-end")


def test_a_bar_lowered_with_no_reason_is_refused_before_the_first_command(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    marker = marker_of(world)
    committed(world, "calc.py", LOWERS)
    refused = checks(capsys, world)["refusal"]
    assert refused["code"] == "bar"
    assert refused["why"].startswith(
        "a task on the fast track does not lower the bar: "
    )
    assert "calc.py" in refused["why"]
    assert not marker.exists()
    found = record_of(world)
    checked = found["landing"]["checked"]
    assert checked["outcome"] == "refused"
    assert "outcomes" not in checked
    assert checked["lowered"][0]["path"] == "calc.py"
    assert (found["task"]["status"], found["task"]["shape"]["track"]) == (
        "shaping",
        "full",
    )
    assert found["journal"][-1]["line"].startswith(f"{SLUG} lowers the bar")
    end = check_end(world)
    assert (end["outcome"], end.get("commands")) == ("refused", None)
    assert "the change lowers the bar with no reason given" in end["say"]


def test_a_criterion_whose_test_passes_on_the_base_is_refused_before_the_first_command(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    committed(world, "tests/check.sh", "true\n", "test: one that passes anywhere")
    criteria_tests(world, TEST)
    marker = marker_of(world)
    refused = checks(capsys, world)["refusal"]
    assert not marker.exists()
    red = tasks.read(world.checkout / ".lem" / "state", SLUG).task.criteria.red
    assert red is not None
    said = checks_red.failed(red)
    assert said is not None
    assert (refused["code"], refused["why"], refused["fix"]) == (
        "criteria",
        said.why,
        said.fix,
    )
    checked = record_of(world)["landing"]["checked"]
    assert checked["outcome"] == "refused"
    assert "outcomes" not in checked
    assert checked["criteria"] == [
        {"criterion": 1, "red_on_base": False, "green_on_tip": True}
    ]
    end = check_end(world)
    assert (end["outcome"], end.get("commands")) == ("refused", None)
    assert "the check of the criteria did not pass" in end["say"]


def held() -> bool:
    """Whether a place of this journey's machine is held now (`checks_place.py`)."""
    home = folders.home_for_writing(os.environ)
    return bool(checks_place.holders(home / checks_place.FOLDER))


def logged(
    monkeypatch: pytest.MonkeyPatch,
    owner: object,
    name: str,
    events: list[tuple[str, bool]],
    said: str,
) -> None:
    """Log `said` into `events` each time `owner.name` is called, with whether a place of the
    machine is held then, and call it."""
    real: Callable[..., object] = getattr(owner, name)

    def called(*args: object, **kwargs: object) -> object:
        events.append((said, held()))
        return real(*args, **kwargs)

    monkeypatch.setattr(owner, name, called)


def test_the_criteria_and_the_bar_run_in_the_place_before_the_commands_and_the_tree_after(
    world: World, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    home = folders.home_for_writing(os.environ)
    (home / "machine.toml").write_text("[load]\nstart = 0\nslots = 1\n")
    committed(world, "tests/check.sh", "grep -q receive README.md\n", "test: the word")
    criteria_tests(world, TEST)
    events: list[tuple[str, bool]] = []
    logged(monkeypatch, checks_gate.Gate, "passed", events, "place")
    logged(monkeypatch, checks_gate.Gate, "freed", events, "freed")
    logged(monkeypatch, checks_criteria, "red", events, "criteria")
    logged(monkeypatch, checks_bar, "lowered_of", events, "bar")
    logged(monkeypatch, checks_run, "every", events, "commands")
    logged(monkeypatch, checks_judge, "tree_refusal", events, "tree")
    assert checks(capsys, world)["ok"] is True
    # the judgment after the commands takes the preflight's run of the criteria by its
    # inputs, and reads the bar again
    assert events == [
        ("place", False),
        ("criteria", True),
        ("bar", True),
        ("commands", True),
        ("tree", True),
        ("bar", True),
        ("freed", True),
    ]
    assert "taken" not in check_end(world)
    [criterion] = record_of(world)["landing"]["checked"]["criteria"]
    assert "taken_at" not in criterion
    assert not held()


@pytest.mark.parametrize(
    "command",
    [
        "echo more >> README.md",
        "git -c user.name=t -c user.email=t@t commit -q --allow-empty -m x",
    ],
    ids=["a tracked file", "a commit"],
)
def test_a_command_that_changes_the_tree_is_still_refused_after_the_commands(
    world: World, capsys: pytest.CaptureFixture[str], command: str
) -> None:
    settings(world, f'["{command}"]')
    refused = checks(capsys, world)["refusal"]
    assert refused["code"] == "tracked-change"
    checked = record_of(world)["landing"]["checked"]
    assert checked["outcome"] == "refused"
    assert [one["command"] for one in checked["outcomes"]] == [command]
    # the criteria and the bar were judged before the command ran, and a run that does not
    # pass after it keeps none of them, as when they were judged after it
    for name in EARLY:
        assert name not in checked


def test_criteria_that_change_while_the_commands_run_are_still_refused(
    world: World, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    committed(world, "tests/check.sh", "grep -q receive README.md\n", "test: the word")
    criteria_tests(world, TEST)
    changed = CriterionTest(command="sh tests/check.sh --other", files=TEST.files)
    ran = checks_run.every

    def owner_changes_them(context: frame.Context) -> tuple[Outcome, ...]:
        outcomes = ran(context)
        recorded_tests(world, changed)
        return outcomes

    monkeypatch.setattr(checks_run, "every", owner_changes_them)
    refused = checks(capsys, world)["refusal"]
    assert refused["code"] == "contract-moved"
    assert refused["why"].startswith("the criteria changed while the checks ran")
    checked = record_of(world)["landing"]["checked"]
    assert checked["outcome"] == "refused"
    # the run keeps no result of the criteria before, which a reader would count by its
    # number as one of the criteria of now
    assert "criteria" not in checked
    record = tasks.read(world.checkout / ".lem" / "state", SLUG)
    [untested] = green_checks.shown(record)
    assert untested.text == (
        "criterion 1's test was not seen to fail on the base and pass on the tip"
    )
    assert "the criteria changed while the checks ran" in check_end(world)["say"]


def test_a_refusal_raised_in_the_preflight_leaves_the_run_to_its_commands(
    world: World, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    committed(world, "tests/check.sh", "grep -q receive README.md\n", "test: the word")
    criteria_tests(world, TEST)
    changed = CriterionTest(command="sh tests/check.sh --other", files=TEST.files)
    settings(world, '["false"]')

    def owner_changes_them(gate: object) -> bool:
        recorded_tests(world, changed)
        return False

    # the preflight's run of the criteria is refused as `contract-moved` when it is written:
    # no preflight, and the run of `main` meets its red command first
    monkeypatch.setattr(checks_gate.Gate, "passed", owner_changes_them)
    refused = checks(capsys, world)["refusal"]
    assert refused["code"] == "red", refused
    checked = record_of(world)["landing"]["checked"]
    assert checked["outcome"] == "red"
    assert [one["command"] for one in checked["outcomes"]] == ["false"]
    for name in EARLY:
        assert name not in checked
    assert [one["name"] for one in check_end(world)["commands"]] == ["false"]


def test_a_red_command_keeps_no_result_of_the_criteria_and_no_bar(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    committed(world, "tests/check.sh", "grep -q receive README.md\n", "test: the word")
    committed(world, "calc.py", LOWERS)
    standard(world, LINE + "\n## The bar\n\n- calc.py: the example needs the import\n")
    assert polish(capsys, world)["ok"]
    done: Envelope = polish(capsys, world, "--done")
    assert done["ok"], done
    assert checks(capsys, world)["ok"] is True
    # a run of the criteria's tests on record that the next run takes by its inputs: the
    # commands are no input of it
    red = tasks.read(world.checkout / ".lem" / "state", SLUG).task.criteria.red
    settings(world, '["false"]')
    assert checks(capsys, world)["refusal"]["code"] == "red"
    checked = record_of(world)["landing"]["checked"]
    assert checked["outcome"] == "red"
    for name in EARLY:
        assert name not in checked
    assert "taken" not in check_end(world)
    assert tasks.read(world.checkout / ".lem" / "state", SLUG).task.criteria.red == red


def test_a_base_that_moves_under_the_commands_judges_the_criteria_again_after_them(
    world: World, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    committed(world, "tests/check.sh", "grep -q receive README.md\n", "test: the word")
    criteria_tests(world, TEST)
    ran = checks_run.every

    def fetched(context: frame.Context) -> tuple[Outcome, ...]:
        outcomes = ran(context)
        # the change, but not its test, reaches origin's base while the suite runs, and a
        # fetch brings it in: the merge base of the tip and origin's base holds the change
        run_git(world.worktree, "push", "--quiet", "origin", "HEAD~1:main")
        run_git(world.checkout, "fetch", "--quiet", "origin")
        return outcomes

    monkeypatch.setattr(checks_run, "every", fetched)
    refused = checks(capsys, world)["refusal"]
    assert refused["code"] == "criteria", refused
    red = tasks.read(world.checkout / ".lem" / "state", SLUG).task.criteria.red
    assert red is not None
    assert red.inputs.base == run_git(world.worktree, "rev-parse", "HEAD~1")
    checked = record_of(world)["landing"]["checked"]
    assert checked["outcome"] == "refused"
    assert checked["criteria"][0]["red_on_base"] is False
    assert "outcomes" in checked


def test_a_check_of_the_criteria_that_holds_their_lock_moves_theirs_after_the_commands(
    world: World, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    committed(world, "tests/check.sh", "grep -q receive README.md\n", "test: the word")
    criteria_tests(world, TEST)
    lock = (world.task_folder / checks_red_places.LOCK).open("a+", encoding="utf-8")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    ran = checks_run.every

    def builder_ends(context: frame.Context) -> tuple[Outcome, ...]:
        outcomes = ran(context)
        lock.close()
        return outcomes

    monkeypatch.setattr(checks_run, "every", builder_ends)
    events: list[tuple[str, bool]] = []
    logged(monkeypatch, checks_criteria, "red", events, "criteria")
    logged(monkeypatch, checks_run, "every", events, "commands")
    try:
        passed = checks(capsys, world)
    finally:
        lock.close()
    assert passed["ok"] is True, passed
    # the preflight's check meets the builder's lock and gives way; the run of `main` checks
    # the criteria after the commands
    assert [said for said, _ in events] == ["criteria", "commands", "criteria"]
    checked = record_of(world)["landing"]["checked"]
    assert checked["criteria"] == [
        {"criterion": 1, "red_on_base": True, "green_on_tip": True}
    ]


def test_a_held_lock_leaves_a_bad_criterion_and_a_lowered_bar_to_after_the_commands(
    world: World, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    committed(world, "tests/check.sh", "true\n", "test: one that passes anywhere")
    committed(world, "calc.py", LOWERS)
    criteria_tests(world, TEST)
    marker = marker_of(world)
    lock = (world.task_folder / checks_red_places.LOCK).open("a+", encoding="utf-8")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    ran = checks_run.every

    def builder_ends(context: frame.Context) -> tuple[Outcome, ...]:
        outcomes = ran(context)
        lock.close()
        return outcomes

    monkeypatch.setattr(checks_run, "every", builder_ends)
    try:
        refused = checks(capsys, world)["refusal"]
    finally:
        lock.close()
    # the run of `main`: the suite, then the criteria refuse before the bar is read
    assert marker.exists()
    assert refused["code"] == "criteria", refused
    found = record_of(world)
    assert found["task"]["status"] != "shaping"
    checked = found["landing"]["checked"]
    assert "outcomes" in checked
    assert "lowered" not in checked


def normal(found: object, names: dict[str, str]) -> object:
    """`found` with each full sha by its name in `names` and the moment of the run left out,
    so that two runs on two repositories compare."""
    if isinstance(found, dict):
        return {
            key: normal(value, names) for key, value in found.items() if key != "at"
        }
    if isinstance(found, list):
        return [normal(one, names) for one in found]
    if isinstance(found, str) and SHA.match(found):
        return names.get(found, "a sha")
    return found


# The `checked` of a passed run on the standard track, with a criterion's fresh run and a bar
# lowered with its reason, as the code before the repair (`origin/main` at d4f50fe1) wrote it,
# by `normal`.
BEFORE: dict[str, Any] = {
    "bar_base": "BASE",
    "base": "BASE",
    "criteria": [{"criterion": 1, "green_on_tip": True, "red_on_base": True}],
    "criteria_digest": "2a58f294635f",
    "inputs": "18f30d232d48da84687f58b4d1400464bc646beadb36cb6cffd0f0e32861f04e",
    "lowered": [
        {"how": "# noqa", "path": "calc.py", "reason": "the example needs the import"}
    ],
    "outcome": "passed",
    "outcomes": [
        {
            "command": "grep -q receive README.md",
            "exit": 0,
            "last": "",
            "output": "checks/r1-1-e3b0c44298fc.log",
            "passed": True,
        },
        {
            "command": "test -f README.md",
            "exit": 0,
            "last": "",
            "output": "checks/r1-2-e3b0c44298fc.log",
            "passed": True,
        },
    ],
    "removed": {},
    "size": {"files": 4, "lines": 18},
    "tip": "TIP",
    "tree": "TREE",
}


# The run's end in the journal but its seconds, and the run of the criteria's tests on the
# task's record, of the same run and the same code.
BEFORE_END: dict[str, Any] = {
    "commands": [
        {
            "last": "",
            "name": "grep -q receive README.md",
            "output": "checks/r1-1-e3b0c44298fc.log",
            "passed": True,
        },
        {
            "last": "",
            "name": "test -f README.md",
            "output": "checks/r1-2-e3b0c44298fc.log",
            "passed": True,
        },
    ],
    "kind": "check-end",
    "outcome": "passed",
    "say": "readme-says-receive: the checks passed; the review runs, nothing for you",
    "tip": "TIP",
}
BEFORE_RED: dict[str, Any] = {
    "digest": "2a58f294635f",
    "inputs": {"base": "BASE", "plan": "docs/plans/receive.md", "tip": "TIP"},
    "ok": True,
    "run_without": ["README.md", "calc.py", "docs/plans/receive.md"],
    "tests": [
        {
            "command": "sh tests/check.sh",
            "criterion": 1,
            "files": ["tests/check.sh"],
            "on_base": 1,
            "on_branch": 0,
        }
    ],
}


def test_a_passed_run_keeps_the_evidence_it_kept_before_the_repair(
    world: World, capsys: pytest.CaptureFixture[str]
) -> None:
    committed(world, "tests/check.sh", "grep -q receive README.md\n", "test: the word")
    committed(world, "calc.py", LOWERS, "feat: calc")
    standard(world, LINE + "\n## The bar\n\n- calc.py: the example needs the import\n")
    assert polish(capsys, world)["ok"]
    done: Envelope = polish(capsys, world, "--done")
    assert done["ok"], done
    passed = checks(capsys, world)
    assert passed["ok"], passed
    tip = run_git(world.worktree, "rev-parse", "HEAD")
    names = {
        tip: "TIP",
        run_git(world.worktree, "rev-parse", "HEAD^{tree}"): "TREE",
        run_git(world.worktree, "merge-base", tip, "origin/main"): "BASE",
    }
    found = normal(record_of(world)["landing"]["checked"], names)
    assert found == BEFORE
    end = check_end(world)
    end.pop("seconds")
    assert normal(end, names) == BEFORE_END
    red = normal(record_of(world)["task"]["criteria"]["red"], names)
    assert isinstance(red, dict)
    # one key beside the old ones: the file of what the test printed on the base
    words = red["tests"][0].pop("base_output")
    assert words.startswith("red/criterion-1.1-base-")
    assert red == BEFORE_RED
