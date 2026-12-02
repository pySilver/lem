"""`lem land run SLUG`, the session's one background command for the fixed steps before the
review (`app/landing/fixed_run.py`), on real git and `LocalForge`: a task on the fast track and
one on the standard track go from `ready` to their review's due step with ONE command of the
session each time; a conflict with the base and red checks stop it with the step's own refusal;
the owner's stop at the gate holds on its tip, and a repair's new tip goes on; two runs at one
moment run the checks once, and a session's own `lem land checks` and the command refuse each
other; a fresh session after a dead one finds a valid pass and gets the review at once, or waits
for a run that is still live.

A case that needs a run that goes on starts it in a child of its own.
"""

import subprocess
import sys
from typing import TYPE_CHECKING, Any

import pytest

from journeys.landing.test_base import conflict_on_main, head
from journeys.landing.test_checks import (
    REACH,
    RUNNER,
    TESTS,
    Children,
    machine,
    reached,
    settings,
)
from journeys.test_skeleton import SLUG, lem, made, upto
from journeys.test_standard_track import built, commit, planned, shaped
from lem.app.landing import fixed_look, fixed_run
from lem.model.landing import fixed

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from journeys.test_skeleton import World

type Capsys = pytest.CaptureFixture[str]
type Envelope = dict[str, Any]
RUN = RUNNER.replace('"land", "checks"', '"land", "run"')


def ran(capsys: Capsys, world: World) -> Envelope:
    """`lem land run SLUG`, the session's one command."""
    return lem(capsys, world.checkout, "land", "run", SLUG)


def check_ends(world: World) -> list[str]:
    """The end of each run of the checks in the task's journal."""
    journal = world.record()["journal"]
    return [one["outcome"] for one in journal if one["kind"] == "check-end"]


def test_a_fast_task_goes_from_ready_to_its_review_with_one_session_command(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "start")
    said = ran(capsys, world)
    assert said["code"] == 0
    result = said["result"]
    assert result["ran"] == ["start", "base", "checks"]
    assert (result["due"]["step"], result["due"]["actor"]) == ("read", "session")
    assert "refused" not in result
    assert said["say"] == world.record()["journal"][-1]["say"]
    assert said["next"]["command"] == f"lem land read {SLUG}"
    assert check_ends(world) == ["passed"]


def test_a_fresh_session_with_a_valid_pass_gets_the_review_at_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "start")
    ran(capsys, world)
    again = ran(capsys, world)["result"]
    assert again["ran"] == []
    assert again["due"]["step"] == "read"
    assert check_ends(world) == ["passed"]


def test_a_standard_task_goes_to_its_review_with_one_command_before_and_after_its_polish(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys
) -> None:
    world = made(tmp_path, monkeypatch)
    shaped(capsys, world)
    built(capsys, world, planned(capsys, world))
    first = ran(capsys, world)["result"]
    assert first["ran"] == ["start", "base"]
    assert (first["due"]["step"], first["due"]["actor"]) == ("polish", "session")
    assert lem(capsys, world.checkout, "land", "polish", SLUG)["ok"] is True
    commit(world, {"NOTES.md": "a note the polish pass wrote\n"}, "docs: a note")
    assert lem(capsys, world.checkout, "land", "polish", SLUG, "--done")["ok"] is True
    second = ran(capsys, world)["result"]
    assert second["ran"] == ["checks"]
    assert second["due"]["step"] == "read"


def test_a_conflict_with_the_base_stops_the_command_with_the_bases_own_refusal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "start")
    conflict_on_main(world)
    result = ran(capsys, world)["result"]
    assert result["ran"] == ["start"]
    assert result["refused"]["step"] == "base"
    assert result["refused"]["code"] == "conflict"
    assert "README.md" in result["refused"]["why"]
    assert result["due"]["step"] == "base"
    assert world.record()["landing"]["resolution"]["files"] == ["README.md"]


def test_red_checks_stop_the_command_with_the_runs_own_refusal_and_no_run_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "start")
    settings(world, '["false"]')
    said = ran(capsys, world)
    result = said["result"]
    assert result["ran"] == ["start", "base"]
    assert (result["refused"]["step"], result["refused"]["code"]) == ("checks", "red")
    assert result["refused"]["why"]
    assert said["say"] == world.record()["journal"][-1]["say"]
    assert result["due"]["step"] == "checks"
    assert result["due"]["why"].endswith(
        "; the session takes it: the last run of the checks on this tip is red"
    )
    assert "next" not in said
    again = ran(capsys, world)
    assert again["result"]["ran"] == []
    assert "next" not in again
    held = again["result"]["held"]
    assert (held["outcome"], held["tip"]) == ("red", head(world))
    [failed] = held["commands"]
    assert (failed["name"], failed["passed"]) == ("false", False)
    assert (world.task_folder / failed["output"]).is_file()
    assert check_ends(world) == ["red"]


def test_a_moved_base_does_not_take_a_red_task_past_its_repair(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys
) -> None:
    """The base moves after a red run and before the repair: a fresh command takes no base."""
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "start")
    settings(world, '["test -f FIX.md"]')
    ran(capsys, world)
    tip = head(world)
    world.repo.outside_commit("main", {"OTHER.md": b"another task's change\n"})
    result = ran(capsys, world)["result"]
    assert result["ran"] == []
    assert result["due"]["step"] == "base"
    assert result["held"]["outcome"] == "red"
    assert head(world) == tip
    commit(world, {"FIX.md": "the repair\n"}, "fix: the repair")
    after = ran(capsys, world)["result"]
    assert after["ran"] == ["base", "checks"]
    assert check_ends(world) == ["red", "passed"]


def test_a_refusal_before_the_commands_is_taken_again_once_its_cause_is_gone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys
) -> None:
    """The criterion's words differ from the approved ones in `criteria.md`, outside git: the
    command gives `criteria-differ`, and after the words are put back the same command runs
    the checks on the same tip."""
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "start")
    path = world.task_folder / "criteria.md"
    approved = path.read_text()
    path.write_text(approved.replace("says receive", "says welcome"))
    first = ran(capsys, world)["result"]
    assert first["ran"] == ["start", "base"]
    assert (first["refused"]["step"], first["refused"]["code"]) == (
        "checks",
        "criteria-differ",
    )
    path.write_text(approved)
    second = ran(capsys, world)["result"]
    assert second["ran"] == ["checks"]
    assert second["due"]["step"] == "read"
    assert check_ends(world) == ["refused", "passed"]


@pytest.fixture
def children() -> Iterator[Children]:
    """The children a case starts, each ended when the case ends."""
    held = Children()
    yield held
    held.end_all()
    assert held.left() == []


def child_of(world: World, started: Children, runner: str) -> subprocess.Popen[str]:
    """`lem land run SLUG`, or a session's own `lem land checks SLUG` (`runner`), in a child
    of its own, with the journey's ports."""
    argv = [
        sys.executable,
        "-I",
        "-B",
        "-c",
        runner,
        str(TESTS),
        str(world.repo.checkout.parent),
        str(world.checkout),
        SLUG,
    ]
    proc = subprocess.Popen(
        argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
    )
    started.procs.append(proc)
    return proc


def held_checks(world: World, gate: Path) -> None:
    """Checks whose one command waits for the file `gate`, then passes."""
    line = f"while [ ! -f {gate} ]; do sleep 0.1; done"
    settings(world, f"[\"sh -c '{line}'\"]")


def running(capsys: Capsys, world: World) -> bool:
    """Whether a run of the task's checks holds its step lock now."""
    said = lem(capsys, world.checkout, "land", "checks", SLUG, "--status")
    return bool(said["result"]["running"])


def test_the_owners_stop_at_the_gate_holds_on_its_tip_and_a_new_tip_runs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys, children: Children
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "start")
    machine("0.001")
    proc = child_of(world, children, RUN)

    def waits() -> bool:
        found = lem(capsys, world.checkout, "land", "checks", SLUG, "--status")
        return bool(found["result"]["running"] and found["result"].get("waits"))

    reached(waits, "the gate")
    stopped = lem(capsys, world.checkout, "land", "checks", SLUG, "--stop")["result"]
    assert stopped["stopped"] is True
    proc.communicate(timeout=REACH)
    machine("0")
    result = ran(capsys, world)["result"]
    assert result["ran"] == []
    assert result["due"]["step"] == "checks"
    assert result["due"]["why"].endswith(f"; the session takes it: {fixed.STOPPED}")
    assert result["held"]["outcome"] == "stopped"
    assert check_ends(world) == ["stopped"]
    commit(world, {"FIX.md": "the repair\n"}, "fix: the repair")
    after = ran(capsys, world)["result"]
    assert after["ran"] == ["checks"]
    assert check_ends(world) == ["stopped", "passed"]


def test_the_owners_word_to_go_on_takes_a_moved_base_then_the_checks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys, children: Children
) -> None:
    """The owner stopped the checks, the base moved meanwhile, and his word to go on is one
    command: `lem land run SLUG --go-on`."""
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "start")
    machine("0.001")
    proc = child_of(world, children, RUN)

    def waits() -> bool:
        found = lem(capsys, world.checkout, "land", "checks", SLUG, "--status")
        return bool(found["result"]["running"] and found["result"].get("waits"))

    reached(waits, "the gate")
    lem(capsys, world.checkout, "land", "checks", SLUG, "--stop")
    proc.communicate(timeout=REACH)
    machine("0")
    world.repo.outside_commit("main", {"OTHER.md": b"another task's change\n"})
    held = ran(capsys, world)["result"]
    assert (held["ran"], held["due"]["step"]) == ([], "base")
    said = lem(capsys, world.checkout, "land", "run", SLUG, "--go-on")["result"]
    assert said["ran"] == ["base", "checks"]
    assert said["due"]["step"] == "read"
    assert check_ends(world) == ["stopped", "passed"]


def test_two_runs_at_one_moment_run_the_checks_once_and_the_second_waits_for_the_first(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys, children: Children
) -> None:
    """The second is also a fresh session's command after a dead one whose run still lives."""
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "start")
    gate = tmp_path / "go"
    held_checks(world, gate)
    first = child_of(world, children, RUN)
    reached(lambda: running(capsys, world), "the first run's checks")
    refused = lem(capsys, world.checkout, "land", "checks", SLUG)["refusal"]
    assert refused["code"] == "step-held"
    pauses: list[float] = []

    def sleep(seconds: float) -> None:
        pauses.append(seconds)
        gate.touch()
        first.communicate(timeout=REACH)

    second = fixed_run.run(world.checkout, SLUG, fixed_look.Pause(sleep=sleep))
    assert first.returncode == 0
    assert pauses == [fixed_look.LOOK]
    assert check_ends(world) == ["passed"]
    outcome = bytes(second.outcome or b"")
    assert b'"step":"read"' in outcome
    assert b'"ran":[]' in outcome


def test_a_sessions_own_checks_hold_the_command_until_they_end(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys, children: Children
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "start")
    gate = tmp_path / "go"
    held_checks(world, gate)
    assert lem(capsys, world.checkout, "land", "start", SLUG)["ok"] is True
    assert lem(capsys, world.checkout, "land", "base", SLUG)["ok"] is True
    session = child_of(world, children, RUNNER)
    reached(lambda: running(capsys, world), "the session's own run")

    def sleep(_seconds: float) -> None:
        gate.touch()
        session.communicate(timeout=REACH)

    said = fixed_run.run(world.checkout, SLUG, fixed_look.Pause(sleep=sleep))
    assert session.returncode == 0
    assert b'"ran":[]' in bytes(said.outcome or b"")
    assert check_ends(world) == ["passed"]
